# Starts the backend (port 8000) and the frontend (port 5173) in two windows,
# then opens the app in your browser.
#   powershell -ExecutionPolicy Bypass -File .\run.ps1
$root = $PSScriptRoot

Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; & '$root\.venv\Scripts\python.exe' -m uvicorn api:app --reload"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"

Start-Sleep -Seconds 5
Start-Process "http://localhost:5173"
Write-Host "Backend: http://127.0.0.1:8000/docs   Frontend: http://localhost:5173"
Write-Host "Close the two new windows to stop the app."
