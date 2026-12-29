param(
    [string]$RepoUrl = "https://github.com/beyelin6/vmax-teaching-skills.git",
    [string]$Branch = "main",
    [string]$CodexSkillsDir = "$HOME\.codex\skills",
    [string]$CacheDir = "$HOME\.codex\vmax-teaching-skills-cache",
    [switch]$DryRun,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$temporaryDryRunCache = $null

function Write-Step([string]$Message) {
    Write-Host "[V-MAX SYNC] $Message"
}

function Ensure-Git {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        throw "git command not found. Install Git before running this sync script."
    }
}

function Read-SkillVersion([string]$SkillFile) {
    if (-not (Test-Path $SkillFile)) { return $null }
    $content = Get-Content -Raw -Encoding UTF8 $SkillFile
    $match = [regex]::Match($content, '(?m)^版本：\s*([^\r\n]+)')
    if ($match.Success) { return $match.Groups[1].Value.Trim() }
    $frontMatter = [regex]::Match($content, '(?ms)^---\s*(.*?)\s*---')
    if ($frontMatter.Success) {
        $versionMatch = [regex]::Match($frontMatter.Groups[1].Value, '(?m)^version:\s*["'']?([^\r\n"'']+)')
        if ($versionMatch.Success) { return $versionMatch.Groups[1].Value.Trim() }
    }
    return $null
}

function Invoke-SyncGit {
    & git @args
    if ($LASTEXITCODE -ne 0) {
        throw "Git $($args -join ' ') failed with exit code $LASTEXITCODE. Skill sync stopped."
    }
}

Ensure-Git

$cacheParent = Split-Path -Parent $CacheDir
if (-not (Test-Path $cacheParent)) {
    if (-not $DryRun) { New-Item -ItemType Directory -Force -Path $cacheParent | Out-Null }
}

if (-not (Test-Path (Join-Path $CacheDir ".git"))) {
    Write-Step "Local cache not found; cloning repository."
    if (-not $DryRun) {
        Invoke-SyncGit clone --depth 1 --branch $Branch $RepoUrl $CacheDir | Out-Host
    } else {
        $temporaryDryRunCache = Join-Path ([System.IO.Path]::GetTempPath()) ("vmax-dryrun-" + [guid]::NewGuid().ToString("N"))
        Invoke-SyncGit clone --depth 1 --branch $Branch $RepoUrl $temporaryDryRunCache | Out-Host
        $CacheDir = $temporaryDryRunCache
    }
} else {
    Write-Step "Refreshing repository cache from GitHub."
    if (-not $DryRun) {
        Invoke-SyncGit -C $CacheDir fetch origin $Branch --depth 1 | Out-Host
        Invoke-SyncGit -C $CacheDir reset --hard "origin/$Branch" | Out-Host
        Invoke-SyncGit -C $CacheDir clean -fd | Out-Host
    }
}

$sourceCommit = (Invoke-SyncGit -C $CacheDir rev-parse --verify HEAD).Trim()
if ($sourceCommit -notmatch '^[0-9a-f]{40}$') { throw 'Could not verify the source commit.' }

$sourceSkills = Join-Path $CacheDir "skills"
if (-not (Test-Path $sourceSkills)) {
    throw "Repository does not contain a skills directory: $sourceSkills"
}

if (-not (Test-Path $CodexSkillsDir)) {
    Write-Step "Creating Codex skills directory: $CodexSkillsDir"
    if (-not $DryRun) { New-Item -ItemType Directory -Force -Path $CodexSkillsDir | Out-Null }
}

$skillDirs = Get-ChildItem -Path $sourceSkills -Directory | Where-Object {
    Test-Path (Join-Path $_.FullName "SKILL.md")
} | Sort-Object Name

if (-not $skillDirs) {
    throw "No valid skills containing SKILL.md were found in $sourceSkills"
}

function Get-SkillFileHash([string]$Path) {
    $stream = [IO.File]::OpenRead($Path)
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-', '') }
    finally { $stream.Dispose(); $sha.Dispose() }
}

function Get-SkillDigest([string]$Directory) {
    $root = Get-Item -Force -LiteralPath $Directory
    if (-not $root.PSIsContainer -or ($root.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "CONFLICT: unsafe skill directory $Directory"
    }
    $lines = foreach ($file in (Get-ChildItem -Force -LiteralPath $Directory -Recurse | Sort-Object FullName)) {
        if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "CONFLICT: linked skill file $file" }
        $relative = $file.FullName.Substring($root.FullName.Length)
        $hash = if ($file.PSIsContainer) { 'DIR' } else { (Get-SkillFileHash $file.FullName) }
        "$relative $hash"
    }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($lines -join "`n")))).Replace('-', '')
    } finally { $sha.Dispose() }
}

function Test-LegacyTree([string]$Commit, [string]$Name, [string]$Directory) {
    # A missing historic digest is not proof of ownership. Compare all blobs,
    # including support files, with the exact previously recorded Git tree.
    if ($Commit -notmatch '^[0-9a-f]{40}$') { return $false }
    $prefix = "skills/$Name/"
    if (-not (git -C $CacheDir rev-parse --verify --quiet "$Commit^{commit}")) {
        if ($DryRun) { return $false }
        & git -C $CacheDir fetch --no-tags --depth 1 origin $Commit 2>$null | Out-Null
        if ($LASTEXITCODE -ne 0) { return $false }
    }
    $expected = @{}
    $rows = & git -C $CacheDir -c core.quotePath=false ls-tree -r $Commit -- $prefix
    if ($LASTEXITCODE -ne 0 -or -not $rows) { return $false }
    foreach ($row in $rows) {
        if ($row -notmatch '^100(?:644|755) blob ([0-9a-f]{40})\t(.+)$') { return $false }
        $path = $Matches[2]
        if (-not $path.StartsWith($prefix) -or $expected.ContainsKey($path)) { return $false }
        $expected[$path] = $Matches[1]
    }
    $base = (Get-Item -LiteralPath $Directory).FullName
    foreach ($local in (Get-ChildItem -LiteralPath $Directory -Recurse -Force)) {
        $path = $prefix + $local.FullName.Substring($base.Length + 1).Replace('\','/')
        if ($local.PSIsContainer) {
            if (-not ($expected.Keys | Where-Object { $_.StartsWith("$path/") })) { return $false }
            continue
        }
        if (-not $expected.ContainsKey($path)) { return $false }
        # Apply Git's checkout text policy (e.g. Windows CRLF) for this path.
        $blob = & git -C $CacheDir hash-object "--path=$path" -- $local.FullName
        if ($LASTEXITCODE -ne 0 -or $blob -ne $expected[$path]) { return $false }
        $expected.Remove($path)
    }
    return ($expected.Count -eq 0)
}

$manifestPath = Join-Path $CodexSkillsDir ".vmax-managed-skills.json"
$previous = @{}
if (Test-Path -LiteralPath $manifestPath) {
    if ((Get-Item -LiteralPath $manifestPath -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "CONFLICT: linked manifest"
    }
    $old = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($old.repository -ne $RepoUrl -or $old.codex_skills_dir -ne $CodexSkillsDir) {
        throw "CONFLICT: different managed source or destination"
    }
    foreach ($entry in $old.skills) { $previous[$entry.name] = $entry }
}
$digests = @{}
$checked = @{}
$custom = @{}
foreach ($skill in $skillDirs) {
    $text = Get-Content -LiteralPath (Join-Path $skill.FullName 'SKILL.md') -Raw -Encoding UTF8
    $header = [regex]::Match($text, '(?ms)\A---\s*\r?\n(.*?)^---\s*$')
    $names = [regex]::Matches($header.Groups[1].Value, '(?m)^name:[ \t]*([^\r\n]+)')
    $name = $skill.Name
    if ($names.Count -ne 1 -or $names[0].Groups[1].Value.Trim() -cne $name -or
        $name -cnotmatch '^[a-z0-9-]+$' -or $digests.ContainsKey($name)) {
        throw "CONFLICT: invalid or duplicate skill name $name"
    }
    $digests[$name] = Get-SkillDigest $skill.FullName
    $dst = Join-Path $CodexSkillsDir $name
    if (Test-Path -LiteralPath "$dst.previous") { throw "CONFLICT: existing recovery backup $dst.previous" }
    if (Test-Path -LiteralPath $dst) {
        $entry = $previous[$name]
        $actual = Get-SkillDigest $dst
        $checked[$name] = $actual
        $owned = $entry -and $entry.destination -eq $dst -and $entry.source -eq "skills/$name"
        $verified = $actual -eq $entry.tree_sha256 -or $actual -eq $digests[$name]
        if ($owned -and -not $verified -and -not $entry.tree_sha256) {
            $verified = Test-LegacyTree $old.source_commit $name $dst
        }
        # Pre-path manifests: adopt only a single, byte-identical official file.
        if ($entry -and -not $entry.source -and -not $entry.destination -and
            -not $entry.tree_sha256 -and -not $entry.skill_sha256) {
            $localFiles = @(Get-ChildItem -Force -LiteralPath $dst)
            if ($localFiles.Count -eq 1 -and $localFiles[0].Name -ceq 'SKILL.md' -and
                -not $localFiles[0].PSIsContainer -and
                (Get-SkillFileHash $localFiles[0].FullName) -eq (Get-SkillFileHash (Join-Path $skill.FullName 'SKILL.md'))) {
                $owned = $true
                $verified = $true
            }
        }
        if (-not $owned -or -not $verified) {
            $custom[$name] = $true
            if (-not $Force -and -not $DryRun) { throw "CONFLICT: unmanaged or modified skill $name" }
        }
    }
}

$managed = @()
foreach ($skill in $skillDirs) {
    $src = $skill.FullName
    $dst = Join-Path $CodexSkillsDir $skill.Name
    $version = Read-SkillVersion (Join-Path $src "SKILL.md")
    $action = if (Test-Path $dst) { "update" } else { "install" }
    if ($custom[$skill.Name]) {
        $action = if ($Force) { "backup_and_replace_custom" } else { "skipped_custom" }
    }

    $versionLabel = if ($version) { " v$version" } else { "" }
    Write-Step "$action $($skill.Name)$versionLabel"

    if (-not $DryRun) {
        $stage = Join-Path (Split-Path -Parent $dst) ("." + $skill.Name + ".sync-" + [guid]::NewGuid().ToString("N"))
        $backup = "$dst.previous"
        if ($custom[$skill.Name]) {
            $backup = Join-Path (Split-Path -Parent $CodexSkillsDir) ($skill.Name + ".saved-" + [guid]::NewGuid().ToString("N"))
            Write-Step "Preserving custom directory at $backup"
        }
        New-Item -ItemType Directory -Force -Path $stage | Out-Null
        robocopy $src $stage /MIR /R:2 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
        $rc = $LASTEXITCODE
        if ($rc -ge 8) {
            Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
            throw "robocopy failed for $($skill.Name) with exit code $rc"
        }
        if ((Get-SkillDigest $stage) -ne $digests[$skill.Name]) { throw "CONFLICT: staged copy differs" }
        if (Test-Path -LiteralPath $backup) { throw "CONFLICT: backup appeared during sync" }
        if (Test-Path -LiteralPath $dst) {
            if ((Get-SkillDigest $dst) -ne $checked[$skill.Name]) { throw "CONFLICT: destination changed during sync" }
            Move-Item -LiteralPath $dst -Destination $backup
        }
        try {
            Move-Item -LiteralPath $stage -Destination $dst
            if (-not $custom[$skill.Name] -and (Test-Path $backup)) { Remove-Item -LiteralPath $backup -Recurse -Force }
        } catch {
            if (Test-Path $dst) { Remove-Item -LiteralPath $dst -Recurse -Force -ErrorAction SilentlyContinue }
            if (Test-Path $backup) { Move-Item -LiteralPath $backup -Destination $dst }
            throw
        }
    }

    $managed += [ordered]@{
        skill_sha256 = (Get-SkillFileHash (Join-Path $src "SKILL.md"))
        tree_sha256 = $digests[$skill.Name]
        name = $skill.Name
        version = $version
        source = "skills/$($skill.Name)"
        destination = $dst
        action = $action
    }
}

$report = [ordered]@{
    schema = "vmax-codex-skill-sync/1.0"
    repository = $RepoUrl
    branch = $Branch
    source_commit = $sourceCommit
    synced_at = (Get-Date).ToString("o")
    cache_dir = $CacheDir
    codex_skills_dir = $CodexSkillsDir
    skill_count = $managed.Count
    skills = $managed
    note = "Only V-MAX skill directories discovered from the repository are mirrored. Unrelated Codex skills are not touched."
}

if (-not $DryRun) {
    $report | ConvertTo-Json -Depth 6 | Set-Content -Path $manifestPath -Encoding UTF8
}

Write-Step "Completed. Discovered $($managed.Count) V-MAX skills."
Write-Step "Managed-skill manifest: $manifestPath"
$report | ConvertTo-Json -Depth 6

if ($temporaryDryRunCache -and (Test-Path $temporaryDryRunCache)) {
    Remove-Item -LiteralPath $temporaryDryRunCache -Recurse -Force -ErrorAction SilentlyContinue
}
