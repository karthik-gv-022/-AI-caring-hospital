@echo off
REM Script to start the entire Caring Hospital Hub system on Windows
REM Run this from the project root directory

echo.
echo ======================================
echo Caring Hospital Hub - System Startup
echo ======================================
echo.

REM Start Backend
echo Starting Backend (FastAPI)...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

pip install -q -r requirements.txt

echo.
echo [SUCCESS] Backend starting on http://localhost:8000
echo   - API: http://localhost:8000
echo   - Swagger Docs: http://localhost:8000/docs
echo   - ReDoc: http://localhost:8000/redoc
echo.

REM Start backend in a new window
start "Caring Hospital Hub - Backend" cmd /k "python -m uvicorn main:app --reload --port 8000"

timeout /t 3 /nobreak

REM Start Frontend
echo Starting Frontend (React + Vite)...
cd ..\frontend

if not exist "node_modules" (
    echo Installing dependencies...
    call npm install -q
)

echo.
echo [SUCCESS] Frontend starting on http://localhost:8081
echo.

REM Start frontend in a new window
start "Caring Hospital Hub - Frontend" cmd /k "npm run dev"

timeout /t 3 /nobreak

echo.
echo ======================================
echo [SUCCESS] System Started!
echo ======================================
echo.
echo Access the application:
echo   Frontend: http://localhost:8081
echo.
echo API Documentation:
echo   Swagger: http://localhost:8000/docs
echo   ReDoc: http://localhost:8000/redoc
echo.
echo Backend: http://localhost:8000
echo.
echo To stop, close the command windows or press Ctrl+C in each.
echo.
pause
