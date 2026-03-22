param (
    [Parameter(Mandatory=$true)]
    [string]$Command,
    
    [Parameter(Mandatory=$true)]
    [string]$InputPath,
    
    [Parameter(Mandatory=$true)]
    [string]$Target,
    
    [switch]$VerboseLog,
    [switch]$Module,
    [switch]$DryRun
)

$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$PSScriptRoot\.."

$argsList = @("relift.py", $Command, "--input", $InputPath, "--target", $Target)

if ($VerboseLog) { $argsList += "--verbose" }
if ($Module) { $argsList += "--module" }
if ($DryRun) { $argsList += "--dry-run" }

$env:PYTHONPATH = "$PWD"
Write-Host "Running: python $argsList" -ForegroundColor Cyan
python @argsList
