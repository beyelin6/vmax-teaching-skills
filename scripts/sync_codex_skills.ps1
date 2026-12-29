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

function Get-SkillDigest([string]$Directory) {
    $root = Get-Item -Force -LiteralPath $Directory
    if (-not $root.PSIsContainer -or ($root.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw "CONFLICT: unsafe skill directory $Directory"
    }
    $lines = foreach ($file in (Get-ChildItem -Force -LiteralPath $Directory -Recurse | Sort-Object FullName)) {
        if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "CONFLICT: linked skill file $file" }
        $relative = $file.FullName.Substring($root.FullName.Length)
        $hash = if ($file.PSIsContainer) { 'DIR' } else { (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash }
        "$relative $hash"
    }
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($lines -join "`n")))).Replace('-', '')
    } finally { $sha.Dispose() }
}

function Test-MatchesHistoricalSkill([string]$SkillName, [string]$DstSkillMd) {
    if (-not (Test-Path -LiteralPath $DstSkillMd) -or -not (Test-Path (Join-Path $CacheDir ".git"))) { return $false }
    $dstHash = (Get-FileHash -Algorithm SHA256 -Path $DstSkillMd).Hash
    $rel = "skills/$SkillName/SKILL.md"
    $commits = & git -C $CacheDir log -n 20 --format=%H -- $rel 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $commits) { return $false }
    foreach ($c in $commits) {
        $tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("vmax-hist-" + [guid]::NewGuid().ToString("N") + ".md")
        try {
            & cmd /c "git -C `"$CacheDir`" show ${c}:${rel} > `"$tmp`" 2>nul"
            if ($LASTEXITCODE -eq 0 -and (Test-Path $tmp)) {
                $histHash = (Get-FileHash -Algorithm SHA256 -Path $tmp).Hash
                if ($histHash -eq $dstHash) { return $true }
            }
        } finally {
            if (Test-Path $tmp) { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
        }
    }
    return $false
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
        $legacyOk = ($entry -and -not $entry.tree_sha256 -and (Test-MatchesHistoricalSkill -SkillName $name -DstSkillMd (Join-Path $dst 'SKILL.md')))
        if (-not $entry -or (($entry.destination -and $entry.destination -ne $dst)) -or
            (-not $legacyOk -and $actual -ne $entry.tree_sha256 -and $actual -ne $digests[$name])) {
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
        skill_sha256 = (Get-FileHash -LiteralPath (Join-Path $src "SKILL.md") -Algorithm SHA256).Hash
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
