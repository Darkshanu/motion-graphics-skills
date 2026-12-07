$ErrorActionPreference = "Stop"

$ArchiveUrl = "https://github.com/Darkshanu/motion-graphics-skills/archive/refs/heads/main.zip"
$InstallHome = Join-Path $HOME ".motion-graphics-skills"
$LocalDir = if ($PSScriptRoot) { $PSScriptRoot } else { "" }

if ($LocalDir -and (Test-Path (Join-Path $LocalDir "skills"))) {
    $RepoDir = $LocalDir
} else {
    $RepoDir = $InstallHome
    $ZipPath = Join-Path $env:TEMP "motion-graphics-skills-main.zip"
    $ExtractDir = Join-Path $env:TEMP "motion-graphics-skills-extract"
    Invoke-WebRequest -UseBasicParsing -Uri $ArchiveUrl -OutFile $ZipPath
    if (Test-Path $ExtractDir) { Remove-Item -Recurse -Force $ExtractDir }
    Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force
    if (Test-Path $InstallHome) { Remove-Item -Recurse -Force $InstallHome }
    Move-Item -Path (Join-Path $ExtractDir "motion-graphics-skills-main") -Destination $InstallHome
    Remove-Item -Force $ZipPath -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $ExtractDir -ErrorAction SilentlyContinue
}

$SkillsSrc = Join-Path $RepoDir "skills"
$Targets = @(
    (Join-Path $HOME ".claude\skills"),
    (Join-Path $HOME ".cursor\skills"),
    (Join-Path $HOME ".gemini\skills"),
    (Join-Path $HOME ".gemini\antigravity\skills")
)

Write-Host "Installing Motion Graphics Agent Skills from $RepoDir..."
foreach ($Target in $Targets) {
    New-Item -ItemType Directory -Force -Path $Target | Out-Null
    Get-ChildItem -Directory $SkillsSrc | ForEach-Object {
        $Dest = Join-Path $Target $_.Name
        if (Test-Path $Dest) {
            Remove-Item -Recurse -Force $Dest
        }
        Copy-Item -Recurse -Force $_.FullName $Dest
    }
    Write-Host "  -> Installed skills into $Target"
}

Write-Host ""
Write-Host "Done! Configure the MCP server with: python $(Join-Path $RepoDir 'cli.py') --mcp"
