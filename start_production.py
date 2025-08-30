#!/usr/bin/env python3

import subprocess
import sys
import time
import os
from pathlib import Path

def start_backend_only():
    """Start only the FastAPI backend which serves the built React app"""
    print("Starting FastAPI backend on port 8000...")
    print("Backend will serve the built React frontend from /dist")
    
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)
    
    # Start backend using uvicorn directly
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", 
        "app.api:app", 
        "--host", "0.0.0.0", 
        "--port", "8000", 
        "--reload"
    ])
    
    return backend_process

def main():
    print("Starting FastAPI server (serving built React app)...")
    
    try:
        # Start only backend
        backend = start_backend_only()
        print(f"Backend started with PID: {backend.pid}")
        
        print("✅ Server is running!")
        print("🌐 Access your app at: http://localhost:8000")
        print("📚 API Docs at: http://localhost:8000/docs")
        print("🎯 React app served by FastAPI")
        
        # Wait for the process
        try:
            backend.wait()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            backend.terminate()
            
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()