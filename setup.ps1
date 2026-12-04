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

# Optional extras for screenshots (QR/face blurring, text reading). The app works without them.
& "$PSScriptRoot\.venv\Scripts\python.exe" -m pip install -r backend\requirements-image.txt
if ($LASTEXITCODE -ne 0) {
    Write-Warning "The optional screenshot packages could not be installed. Pasted text still works; screenshots will say what is missing."
}

Push-Location frontend
npm install
$npmCode = $LASTEXITCODE
Pop-Location
if ($npmCode -ne 0) { throw "Installing the frontend packages failed. Read the messages above and run setup again." }

Write-Host ""
if (-not (Get-Command tesseract -ErrorAction SilentlyContinue) -and -not (Test-Path "C:\Program Files\Tesseract-OCR\tesseract.exe")) {
    Write-Host "Note: Tesseract OCR is not installed, so screenshots cannot be read yet (see README, Screenshots)."
}
Write-Host "Setup complete. Start the app with:"
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run.ps1"
