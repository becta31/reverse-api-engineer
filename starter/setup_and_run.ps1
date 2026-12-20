# Run from the cloned repository on Windows 11 x64.
param([switch]$FromFork)
$ErrorActionPreference = 'Stop'
function Invoke-Checked {
    param([string]$Command, [string[]]$Arguments)
    & $Command @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Command failed (exit $LASTEXITCODE)" }
}
if (-not [Environment]::Is64BitOperatingSystem) { throw '64-bit Windows required.' }
Invoke-Checked python @('-c', 'import sys; assert sys.version_info >= (3,11) and sys.maxsize > 2**32')
Invoke-Checked node @('-e', 'process.exit(Number(process.versions.node.split(".")[0]) >= 20 ? 0 : 1)')
Get-Command npx, uv -ErrorAction Stop | Out-Null
if ($FromFork) {
    Push-Location (Split-Path -Parent $PSScriptRoot)
    try {
        Invoke-Checked uv @('sync', '--extra', 'manual')
        Invoke-Checked uv @('run', 'playwright', 'install', 'chromium')
    } finally { Pop-Location }
} else {
    Invoke-Checked uv @('tool', 'install', 'reverse-api-engineer[manual]')
    Invoke-Checked uv @('tool', 'run', '--from', 'reverse-api-engineer[manual]', 'playwright', 'install', 'chromium')
}
$dir = Join-Path $HOME '.reverse-api'
$config = Join-Path $dir 'config.json'
$template = Join-Path $PSScriptRoot 'rae-config.json'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
if ((Test-Path $config) -and ((Get-FileHash $config).Hash -ne (Get-FileHash $template).Hash)) {
    Copy-Item $config "$config.bak.$(Get-Date -Format yyyyMMdd-HHmmssfff).$PID"
}
if (!(Test-Path $config) -or ((Get-FileHash $config).Hash -ne (Get-FileHash $template).Hash)) {
    Copy-Item $template $config -Force
}
if ($FromFork) {
    Push-Location (Split-Path -Parent $PSScriptRoot)
    try { Invoke-Checked uv @('run', 'reverse-api-engineer') } finally { Pop-Location }
} else {
    Invoke-Checked uv @('tool', 'run', '--from', 'reverse-api-engineer[manual]', 'reverse-api-engineer')
}
