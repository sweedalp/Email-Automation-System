@echo off
echo ================================================================
echo         EMAIL AUTOMATION SYSTEM - STARTUP SCRIPT
echo ================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if Node is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo [1/4] Checking Python dependencies...
pip show flask >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing Python dependencies...
    pip install -r requirements.txt
)

echo [2/4] Checking Frontend dependencies...
if not exist "frontend\node_modules" (
    echo Installing Frontend dependencies...
    cd frontend
    call npm install
    cd ..
)

echo [3/4] Starting Flask Backend Server...
echo Backend will run on: http://localhost:5000
start "Flask Backend" cmd /k "python app.py"
timeout /t 5 /nobreak >nul

echo [4/4] Starting React Frontend Server...
echo Frontend will run on: http://localhost:3000
cd frontend
start "React Frontend" cmd /k "npm run dev"
cd ..

echo.
echo ================================================================
echo                    SERVERS STARTING...
echo ================================================================
echo.
echo Backend:  http://localhost:5000 (Flask API)
echo Frontend: http://localhost:3000 (React App)
echo.
echo Two terminal windows have been opened.
echo The browser should open automatically at http://localhost:3000
echo.
echo To stop: Close both terminal windows or press Ctrl+C in each
echo ================================================================
echo.

timeout /t 3 /nobreak >nul
start http://localhost:3000

echo Press any key to return to this window...
pause >nul
