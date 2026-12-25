# LCEDA AI PCB Studio — One-line Windows Skill Installer
# Usage:
#   irm https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.ps1 | iex
# Optional target override:
#   $env:LCEDA_STUDIO_TARGET = "codex"   # "agents" (default) | "codex" | "claude" | "local"

$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/xysx90301-code/lceda-ai-pcb-studio.git"
$Target = if ($env:LCEDA_STUDIO_TARGET) { $env:LCEDA_STUDIO_TARGET.ToLower() } else { "agents" }

switch ($Target) {
    "codex"  { $BaseDir = Join-Path $env:USERPROFILE ".codex\skills" }
    "claude" { $BaseDir = Join-Path $env:USERPROFILE ".claude\skills" }
    "local"  { $BaseDir = Join-Path (Get-Location) ".agents\skills" }
    default  { $BaseDir = Join-Path $env:USERPROFILE ".agents\skills" }
}

$SkillDest = Join-Path $BaseDir "lceda-ai-pcb-studio"
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("lceda_studio_install_" + [Guid]::NewGuid().ToString("N").Substring(0, 8))

Write-Host "[LCEDA AI PCB Studio] Installing skill -> $SkillDest" -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $BaseDir | Out-Null

try {
    git clone --depth 1 --branch main $RepoUrl $TmpDir | Out-Null
    $SkillSrc = Join-Path $TmpDir "skills\lceda-ai-pcb-studio"
    if (Test-Path $SkillDest) { Remove-Item -Recurse -Force $SkillDest }
    Copy-Item -Recurse -Force $SkillSrc $SkillDest
    Write-Host "[OK] Skill installed at: $SkillDest" -ForegroundColor Green
    Write-Host "Tip: Run 'git clone $RepoUrl' to also use tools/physics_audit.py and tools/build_3d_studio.py." -ForegroundColor Gray
}
finally {
    if (Test-Path $TmpDir) { Remove-Item -Recurse -Force $TmpDir }
}
