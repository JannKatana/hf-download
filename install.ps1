<#
.SYNOPSIS
    Installs hf_download as a global `hf_download` command (Windows).

.DESCRIPTION
    Copies hf_download.py into the install directory, creates a .cmd shim
    that runs it via `uv run`, and makes sure the install directory is on
    your user PATH.

.EXAMPLE
    .\install.ps1
    .\install.ps1 -InstallDir "C:\tools\bin"
#>
param(
    [string]$InstallDir = "$env:USERPROFILE\.local\bin"
)

$ErrorActionPreference = "Stop"

# Require uv.
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Error "uv is not installed or not on PATH. Install it from https://docs.astral.sh/uv/ first."
    exit 1
}

$scriptSrc = Join-Path $PSScriptRoot "hf_download.py"
if (-not (Test-Path $scriptSrc)) {
    Write-Error "Could not find hf_download.py next to this installer ($scriptSrc)."
    exit 1
}

# Ensure install dir exists.
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

# Copy the script.
$scriptDst = Join-Path $InstallDir "hf_download.py"
Copy-Item $scriptSrc $scriptDst -Force
Write-Host "Copied script  -> $scriptDst"

# Write the .cmd shim. %~dp0 is the shim's own folder, so it always finds the
# script next to itself; %* forwards all arguments.
$shimPath = Join-Path $InstallDir "hfd.cmd"
@"
@echo off
uv run --script "%~dp0hf_download.py" %*
"@ | Set-Content -Path $shimPath -Encoding ASCII
Write-Host "Created shim   -> $shimPath"

# Remove the old shim name from a previous install, if present.
$oldShim = Join-Path $InstallDir "hf_download.cmd"
if (Test-Path $oldShim) {
    Remove-Item $oldShim -Force
    Write-Host "Removed old    -> $oldShim"
}

# Ensure install dir is on the user PATH.
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$onPath = ($userPath -split ';') -contains $InstallDir
if (-not $onPath) {
    $newPath = if ([string]::IsNullOrEmpty($userPath)) { $InstallDir } else { "$userPath;$InstallDir" }
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    Write-Host "Added to PATH  -> $InstallDir"
    Write-Host "NOTE: open a NEW terminal for the PATH change to take effect." -ForegroundColor Yellow
} else {
    Write-Host "Already on PATH-> $InstallDir"
}

Write-Host ""
Write-Host "Done. Try it:" -ForegroundColor Green
Write-Host '  hfd "https://huggingface.co/<repo>/resolve/main/<file>?download=true"'
