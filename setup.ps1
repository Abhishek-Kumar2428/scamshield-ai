# One-time setup: Python environment + backend packages + frontend packages.
# Run from the project folder:
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Assert-Ok($step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed. Read the messages above, fix the problem and run setup again." }
}

if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python was not found. Install Python 3 and try again." }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw "npm was not found. Install Node.js and try again." }

python -m venv .venv
Assert-Ok "Creating the Python environment"

& "$PSScriptRoot\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
Assert-Ok "Installing the backend packages"

Push-Location frontend
npm install
$npmCode = $LASTEXITCODE
Pop-Location
if ($npmCode -ne 0) { throw "Installing the frontend packages failed. Read the messages above and run setup again." }

Write-Host ""
Write-Host "Setup complete. Start the app with:"
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run.ps1"
