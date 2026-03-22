# Setup PowerShell script for ReLift
Write-Host "Setting up ReLift Environment on Windows..." -ForegroundColor Cyan

# Check Python Python 3.11+
$pyVersion = python --version
if ($pyVersion -match "Python 3\.1[1-9]") {
    Write-Host "Python version OK: $pyVersion" -ForegroundColor Green
} else {
    Write-Host "Warning: Require Python 3.11+. Found $pyVersion" -ForegroundColor Yellow
}

# Check Cargo/Rust
if (Get-Command cargo -ErrorAction SilentlyContinue) {
    Write-Host "Rust toolchain found." -ForegroundColor Green
} else {
    Write-Host "Error: Rust toolchain (cargo) is not installed." -ForegroundColor Red
    exit 1
}

# Build Rust backend
Write-Host "Building Rust Backend..." -ForegroundColor Cyan
Set-Location "$PSScriptRoot\..\src\rust_backend"
cargo build --release
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to build Rust backend." -ForegroundColor Red
    exit 1
}

Write-Host "Setup Completed Successfully!" -ForegroundColor Green
Set-Location "$PSScriptRoot\.."
