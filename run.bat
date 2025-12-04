@echo off
echo Starting Voice AI Assistant...
echo.

:: Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found! Creating one...
    python -m venv venv
    echo.
)

:: Activate virtual environment
call venv\Scripts\activate

:: Install/update dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet
echo.

:: Check if .env exists
if not exist ".env" (
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and configure your API keys.
    echo.
    pause
    exit /b 1
)

:: Load environment variables
for /f "tokens=*" %%a in (.env) do (
    set "%%a"
)

:: Start backend server
echo Starting backend server on http://localhost:8000
echo.
cd backend
start "Backend Server" cmd /k "python main.py"
cd ..

:: Wait a moment for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend server
echo Starting frontend server on http://localhost:3000
echo.
start "Frontend Server" cmd /k "python -m http.server 3000 --directory frontend"

:: Open browser
timeout /t 2 /nobreak >nul
start http://localhost:3000

echo.
echo Voice AI Assistant is running!
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Press any key to stop all servers...
pause >nul

:: Stop servers
taskkill /FI "WindowTitle eq Backend Server*" /T /F >nul 2>&1
taskkill /FI "WindowTitle eq Frontend Server*" /T /F >nul 2>&1

echo Servers stopped.
