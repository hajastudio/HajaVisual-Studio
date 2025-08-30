#!/bin/bash

# Build script for FastAPI + React deployment
echo "Starting build process for FastAPI + React application..."

# Step 1: Build React frontend
echo "Building React frontend..."
cd frontend
npm install
if [ $? -ne 0 ]; then
    echo "Error: npm install failed"
    exit 1
fi

npm run build
if [ $? -ne 0 ]; then
    echo "Error: React build failed"
    exit 1
fi

echo "React frontend built successfully!"
ls -la dist/

# Step 2: Install Python backend dependencies  
echo "Installing Python backend dependencies..."
cd ../backend
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: pip install failed"
    exit 1
fi

echo "Build process completed successfully!"
echo "Frontend build files are in frontend/dist/"
echo "Backend dependencies installed in backend/"