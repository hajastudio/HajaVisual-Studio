#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uvicorn

app = FastAPI(title="Simple FastAPI + React Server")

# Basic health check
@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

# Mount static assets
frontend_dist = Path("frontend/dist")
if frontend_dist.exists():
    # Mount assets
    assets_dir = frontend_dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
        print(f"✅ Assets mounted from: {assets_dir}")

# Serve React app
@app.get("/")
async def serve_react():
    index_path = frontend_dist / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"error": "Frontend not found"}

# Catch-all for React routing
@app.get("/{path:path}")
async def serve_react_routes(path: str):
    if path.startswith("api/"):
        return {"error": "API endpoint not found"}
    
    index_path = frontend_dist / "index.html"  
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"error": "Frontend not found"}

if __name__ == "__main__":
    print("🚀 Starting simple FastAPI + React server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)