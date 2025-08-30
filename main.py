#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn

# Create FastAPI app for deployment
app = FastAPI(title="Creative Asset Management")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Basic API endpoints
@app.get("/api/health")
async def health():
    return {"status": "healthy", "deployment": "working"}

@app.get("/api/entities")
async def get_entities():
    return [
        {"id": 1, "name": "João Programador", "type": "character"},
        {"id": 2, "name": "José", "type": "character"},
        {"id": 3, "name": "Escritório Moderno", "type": "environment"}
    ]

# Mount static files from the dist folder
dist_path = Path("dist")
if dist_path.exists():
    # Mount assets directory with proper MIME types
    assets_path = dist_path / "assets"
    if assets_path.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")
        print(f"✅ Assets mounted: {assets_path}")

# Serve vite.svg and other root files
@app.get("/vite.svg")
async def serve_vite_svg():
    vite_path = dist_path / "vite.svg"
    if vite_path.exists():
        return FileResponse(str(vite_path), media_type="image/svg+xml")
    return FileResponse("frontend/dist/vite.svg", media_type="image/svg+xml")

# Serve React app
@app.get("/")
async def serve_app():
    index_path = dist_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"error": "Frontend not found"}

# SPA routing - catch all
@app.get("/{path:path}")
async def spa_routes(path: str):
    # Skip API routes
    if path.startswith("api"):
        return {"error": "API endpoint not found"}
    
    # Serve React for everything else
    index_path = dist_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"error": "Frontend not found"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)