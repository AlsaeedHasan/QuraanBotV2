# docker-install.ps1
# Run this script in PowerShell as Administrator

Write-Host "=== Docker Desktop Installer for Windows ===" -ForegroundColor Cyan

# Check if winget is available
$winget = Get-Command winget -ErrorAction SilentlyContinue
if (-not $winget) {
    Write-Host "winget not found. Please install Docker Desktop manually from:" -ForegroundColor Red
    Write-Host "https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Check if Docker is already installed
$dockerPath = Get-Command docker -ErrorAction SilentlyContinue
if ($dockerPath) {
    Write-Host "Docker is already installed. Checking version..." -ForegroundColor Green
    docker --version
    $confirm = Read-Host "Do you want to reinstall Docker Desktop? (y/N)"
    if ($confirm -ne 'y') {
        Write-Host "Exiting."
        exit 0
    }
}

Write-Host "Installing Docker Desktop using winget..." -ForegroundColor Cyan
winget install -e --id Docker.DockerDesktop --silent --accept-package-agreements

if ($LASTEXITCODE -eq 0) {
    Write-Host "Docker Desktop installed successfully." -ForegroundColor Green
    Write-Host "Docker Desktop should start automatically. If not, launch it from the Start Menu." -ForegroundColor Yellow
    Write-Host "You may need to log out / restart to ensure Docker commands work in terminals." -ForegroundColor Yellow
} else {
    Write-Host "Installation failed. Please try manual installation from:" -ForegroundColor Red
    Write-Host "https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
}