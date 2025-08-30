#!/usr/bin/env python3

import sys
import os
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

# Change to backend directory for imports to work
os.chdir(backend_dir)

# Import the FastAPI app
from app.api import app

# This is the app that uvicorn will serve
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)