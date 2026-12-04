# One-time setup: Python environment + backend packages + frontend packages.
# Run from the project folder:
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -m venv .venv
& "$PSScriptRoot\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt

Push-Location frontend
npm install
Pop-Location

Write-Host ""
Write-Host "Setup complete. Start the app with:"
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run.ps1"
