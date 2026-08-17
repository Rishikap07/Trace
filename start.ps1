cd trace
Start-Process powershell -ArgumentList "-NoExit -Command `"cd frontend; npm run dev`""
Start-Process powershell -ArgumentList "-NoExit -Command `".\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000`""
Start-Process powershell -ArgumentList "-NoExit -Command `".\venv\Scripts\python.exe -u -m app.worker.worker`""
Write-Host "All services have been started automatically in separate windows!" -ForegroundColor Green
