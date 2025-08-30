#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles  
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn

print("🚀 Initializing deployment server...")

app = FastAPI(title="Creative Asset Management - Deployed")

# CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, 
    allow_methods=["*"],
    allow_headers=["*"]
)

# Health endpoint
@app.get("/api/health")
async def health():
    return {"status": "healthy", "server": "working"}

# Basic endpoints for the frontend
@app.get("/api/entities")
async def entities():
    return [{"id": 1, "name": "Character", "type": "character"}]

@app.get("/api/projects") 
async def projects():
    return [{"id": 1, "title": "Creative Project", "status": "active"}]

# Static file serving
frontend_dist = Path("frontend/dist")

if frontend_dist.exists():
    print(f"✅ Frontend found at: {frontend_dist.absolute()}")
    
    # Mount assets with proper MIME types
    assets_dir = frontend_dist / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")
        print(f"✅ Assets mounted: {assets_dir}")
else:
    print("❌ Frontend dist not found!")

# Root route - serve React app
@app.get("/")
async def root():
    index_path = frontend_dist / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"error": "Frontend not available"}

# SPA routing - catch all
@app.get("/{full_path:path}")
async def spa_routing(full_path: str):
    # API routes return 404
    if full_path.startswith("api/"):
        return {"error": f"Endpoint /{full_path} not found"}
    
    # Everything else gets React app
    index_path = frontend_dist / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"error": "Frontend not available"}

if __name__ == "__main__":
    print("🎯 Starting server on 0.0.0.0:8000...")
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    )