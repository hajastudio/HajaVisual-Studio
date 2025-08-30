#!/bin/bash

# Start both backend and frontend concurrently
echo "Starting FastAPI + React development servers..."

# Start backend in background
echo "Starting FastAPI backend on port 8000..."
cd backend && python main.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start frontend
echo "Starting React frontend on port 5173..."
cd ../frontend && npm run dev &
FRONTEND_PID=$!

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID