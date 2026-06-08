#!/bin/bash

echo "================================================"
echo "   AI Hype Tracker - Starting Services"
echo "================================================"

# Start Flask backend in background
echo "[1/2] Starting Flask API server..."
cd "$(dirname "$0")"
python api/server.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend
echo "[2/2] Starting React frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "================================================"
echo "   Services Running!"
echo "================================================"
echo ""
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:5000"
echo ""
echo "   Press Ctrl+C to stop all services..."

# Wait for interrupt
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" INT
wait
