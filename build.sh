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

# Step 2: Copy frontend build to project root for easier deployment access
echo "Copying frontend build files to project root..."
cd ..
if [ -d "dist" ]; then
    rm -rf dist
fi
cp -r frontend/dist ./dist
echo "Frontend files copied to ./dist/"
ls -la dist/

# Step 3: Install Python backend dependencies  
echo "Installing Python backend dependencies..."
cd backend
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: pip install failed"
    exit 1
fi
cd ..

echo "Build process completed successfully!"
echo "✅ Frontend build files available at:"
echo "   - frontend/dist/ (original location)"
echo "   - ./dist/ (project root for deployment)"
echo "✅ Backend dependencies installed"