#!/usr/bin/env python3

import subprocess
import sys
import time
import os
from pathlib import Path

def start_backend():
    """Start the FastAPI backend"""
    print("Starting FastAPI backend on port 8000...")
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)
    
    # Start backend using uvicorn directly to avoid ptrace issues
    backend_process = subprocess.Popen([
        sys.executable, "-m", "uvicorn", 
        "app.api:app", 
        "--host", "0.0.0.0", 
        "--port", "8000", 
        "--reload"
    ])
    
    return backend_process

def start_frontend():
    """Start the React frontend"""
    print("Starting React frontend on port 5173...")
    frontend_dir = Path(__file__).parent / "frontend"
    os.chdir(frontend_dir)
    
    # Start frontend
    frontend_process = subprocess.Popen([
        "npm", "run", "dev", 
        "--", "--host", "0.0.0.0"
    ])
    
    return frontend_process

def main():
    print("Starting FastAPI + React development servers...")
    
    try:
        # Start backend
        backend = start_backend()
        print(f"Backend started with PID: {backend.pid}")
        
        # Wait for backend to start
        time.sleep(5)
        
        # Start frontend  
        frontend = start_frontend()
        print(f"Frontend started with PID: {frontend.pid}")
        
        print("Both servers are running!")
        print("Backend: http://localhost:8000")
        print("Frontend: http://localhost:5173") 
        print("API Docs: http://localhost:8000/docs")
        
        # Wait for both processes
        try:
            backend.wait()
            frontend.wait()
        except KeyboardInterrupt:
            print("\nShutting down servers...")
            backend.terminate()
            frontend.terminate()
            
    except Exception as e:
        print(f"Error starting servers: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()