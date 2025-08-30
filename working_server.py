#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

# Simple FastAPI app
app = FastAPI(title="Creative Asset Management")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Health check endpoint
@app.get("/api/health")
async def health():
    return {"status": "ok", "message": "Server is running!"}

# Basic API endpoints for the frontend
@app.get("/api/entities")
async def get_entities():
    return [{"id": 1, "name": "Sample Entity", "type": "character"}]

@app.get("/api/projects")
async def get_projects():
    return [{"id": 1, "name": "Sample Project", "status": "active"}]

# Serve static files
frontend_path = Path("frontend/dist")
if frontend_path.exists():
    # Mount assets directory
    assets_path = frontend_path / "assets"
    if assets_path.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")
        print(f"✅ Assets mounted from: {assets_path}")

# Serve React app
@app.get("/")
async def serve_frontend():
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"error": "Frontend not built"}

# Catch all routes for React Router
@app.get("/{path:path}")
async def catch_all(path: str):
    # Don't interfere with API routes
    if path.startswith("api/"):
        return {"error": f"API endpoint /{path} not found"}
    
    # Serve React app for all other routes
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"error": "Frontend not built"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting working server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)