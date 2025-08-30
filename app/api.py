# Proxy module to import the FastAPI app from backend
# This allows the deployment command "uvicorn app.api:app" to work from root directory

import sys
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

# Import the actual FastAPI app from backend
from backend.app.api import app

# Re-export the app so deployment can find it
__all__ = ['app']