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

$previousManaged = @{}
$legacyManaged = @{}
$manifestPath = Join-Path $CodexSkillsDir ".vmax-managed-skills.json"
if (Test-Path $manifestPath) {
    try {
        $prevReport = Get-Content -Raw -Encoding UTF8 $manifestPath | ConvertFrom-Json
        foreach ($entry in $prevReport.skills) {
            if ($entry.name -and $entry.skill_sha256) {
                $previousManaged[$entry.name] = $entry.skill_sha256
            } elseif ($entry.name) {
                $legacyManaged[$entry.name] = $true
            }
        }
    } catch { }
}

function Test-MatchesHistoricalSkill([string]$SkillName, [string]$DstHash) {
    if (-not (Test-Path (Join-Path $CacheDir ".git"))) { return $false }
    $rel = "skills/$SkillName/SKILL.md"
    $commits = & git -C $CacheDir log -n 20 --format=%H -- $rel 2>$null
    if ($LASTEXITCODE -ne 0 -or -not $commits) { return $false }
    $sha256 = [System.Security.Cryptography.SHA256]::Create()
    try {
        foreach ($c in $commits) {
            $tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("vmax-hist-" + [guid]::NewGuid().ToString("N") + ".md")
            try {
                & cmd /c "git -C `"$CacheDir`" show ${c}:${rel} > `"$tmp`" 2>nul"
                if ($LASTEXITCODE -eq 0 -and (Test-Path $tmp)) {
                    $histHash = (Get-FileHash -Algorithm SHA256 -Path $tmp).Hash
                    if ($histHash -eq $DstHash) { return $true }
                }
            } finally {
                if (Test-Path $tmp) { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
            }
        }
    } finally {
        $sha256.Dispose()
    }
    return $false
}

$managed = @()
foreach ($skill in $skillDirs) {
    $src = $skill.FullName
    $dst = Join-Path $CodexSkillsDir $skill.Name
    $version = Read-SkillVersion (Join-Path $src "SKILL.md")
    $srcHash = (Get-FileHash -Algorithm SHA256 -Path (Join-Path $src "SKILL.md")).Hash
    $action = if (Test-Path $dst) { "update" } else { "install" }

    if ((Test-Path $dst) -and (-not $Force)) {
        $dstSkillMd = Join-Path $dst "SKILL.md"
        $isManaged = $previousManaged.ContainsKey($skill.Name)
        $isLegacy = $legacyManaged.ContainsKey($skill.Name)
        $isUnmodified = $false
        if (Test-Path $dstSkillMd) {
            $dstHash = (Get-FileHash -Algorithm SHA256 -Path $dstSkillMd).Hash
            if ($dstHash -eq $srcHash) {
                $isUnmodified = $true
            } elseif ($isManaged -and ($dstHash -eq $previousManaged[$skill.Name])) {
                $isUnmodified = $true
            } elseif ($isLegacy -and (Test-MatchesHistoricalSkill -SkillName $skill.Name -DstHash $dstHash)) {
                $isUnmodified = $true
            }
        }
        if (-not $isUnmodified) {
            Write-Step "skip customized or unmanaged skill $($skill.Name) (use -Force to overwrite)"
            $managed += [ordered]@{
                name = $skill.Name
                version = $version
                source = "skills/$($skill.Name)"
                destination = $dst
                action = "skipped_custom"
                skill_sha256 = $previousManaged[$skill.Name]
            }
            continue
        }
    }

    $versionLabel = if ($version) { " v$version" } else { "" }
    Write-Step "$action $($skill.Name)$versionLabel"

    if (-not $DryRun) {
        $stage = Join-Path (Split-Path -Parent $dst) ("." + $skill.Name + ".sync-" + [guid]::NewGuid().ToString("N"))
        $backup = "$dst.previous"
        New-Item -ItemType Directory -Force -Path $stage | Out-Null
        robocopy $src $stage /MIR /R:2 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
        $rc = $LASTEXITCODE
        if ($rc -ge 8) {
            Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
            throw "robocopy failed for $($skill.Name) with exit code $rc"
        }
        if (Test-Path $backup) { Remove-Item -LiteralPath $backup -Recurse -Force }
        if (Test-Path $dst) { Move-Item -LiteralPath $dst -Destination $backup }
        try {
            Move-Item -LiteralPath $stage -Destination $dst
            if (Test-Path $backup) { Remove-Item -LiteralPath $backup -Recurse -Force }
        } catch {
            if (Test-Path $dst) { Remove-Item -LiteralPath $dst -Recurse -Force -ErrorAction SilentlyContinue }
            if (Test-Path $backup) { Move-Item -LiteralPath $backup -Destination $dst }
            throw
        }
    }

    $managed += [ordered]@{
        name = $skill.Name
        version = $version
        source = "skills/$($skill.Name)"
        destination = $dst
        action = $action
        skill_sha256 = $srcHash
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
