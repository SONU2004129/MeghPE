@echo off
echo =========================================
echo Starting MeghPE (Megh Photo Enhancer)
echo =========================================

echo Starting Backend API Server...
start "MeghPE Backend" cmd /k "cd backend && .\venv\Scripts\activate && uvicorn main:app --reload --port 8000"

echo Starting Frontend UI Server...
start "MeghPE Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo Both servers are starting up in new windows.
echo You can access the application at: http://localhost:5173
echo =========================================
