#!/bin/bash

echo "================================================================"
echo "         EMAIL AUTOMATION SYSTEM - STARTUP SCRIPT"
echo "================================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    exit 1
fi

# Check if Node is installed
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js is not installed"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

echo "[1/4] Checking Python dependencies..."
if ! python3 -c "import flask" &> /dev/null; then
    echo "Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

echo "[2/4] Checking Frontend dependencies..."
if [ ! -d "frontend/node_modules" ]; then
    echo "Installing Frontend dependencies..."
    cd frontend
    npm install
    cd ..
fi

echo "[3/4] Starting Flask Backend Server..."
echo "Backend will run on: http://localhost:5000"
python3 app.py &
BACKEND_PID=$!
sleep 5

echo "[4/4] Starting React Frontend Server..."
echo "Frontend will run on: http://localhost:3000"
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "================================================================"
echo "                    SERVERS RUNNING"
echo "================================================================"
echo ""
echo "Backend:  http://localhost:5000 (Flask API)"
echo "Frontend: http://localhost:3000 (React App)"
echo ""
echo "Process IDs:"
echo "  Backend PID:  $BACKEND_PID"
echo "  Frontend PID: $FRONTEND_PID"
echo ""
echo "To stop: Press Ctrl+C"
echo "================================================================"
echo ""

# Open browser
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:3000
elif command -v open &> /dev/null; then
    open http://localhost:3000
fi

# Wait for interrupt
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
