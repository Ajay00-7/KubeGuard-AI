Write-Host "Setting up KubeGuard AI local environment..."

if (!(Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv venv
}

$pipPath = ".\venv\Scripts\pip.exe"

Write-Host "Installing requirements..."
& $pipPath install -q -r .\api\requirements.txt
& $pipPath install -q -r .\ml_engine\requirements.txt
& $pipPath install -q -r .\healing_service\requirements.txt

Write-Host "Starting services in new windows..."

$python = "..\venv\Scripts\python.exe"

# Start ML Engine (port 8001)
Start-Process powershell.exe -ArgumentList "-NoExit -Command `"& { cd ml_engine; & $python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload }`""

# Start Healing Service (port 8002)
Start-Process powershell.exe -ArgumentList "-NoExit -Command `"& { cd healing_service; & $python -m uvicorn main:app --host 0.0.0.0 --port 8002 --reload }`""

# Start API (port 8000)
Start-Sleep -Seconds 3
Start-Process powershell.exe -ArgumentList "-NoExit -Command `"& { cd api; & $python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload }`""

Write-Host "Services are booting up in separate windows!"
Write-Host "Check http://localhost:8000/docs for the API Swagger UI"
