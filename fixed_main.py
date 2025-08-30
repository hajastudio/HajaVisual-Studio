#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn

app = FastAPI(title="Creative Asset Management")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# API ROUTES FIRST - before static files
@app.get("/api/health")
async def health():
    return {"status": "healthy", "deployment": "working"}

@app.get("/api/entities")
async def get_entities():
    return [
        {"id": 1, "name": "João Programador", "type": "character"},
        {"id": 2, "name": "José", "type": "character"}
    ]

# STATIC FILES MOUNTING - after API routes
dist_path = Path("dist")

# Mount assets directory BEFORE catch-all routes
if dist_path.exists():
    assets_path = dist_path / "assets"
    if assets_path.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")
        print(f"✅ Assets mounted from: {assets_path}")

# Specific files
@app.get("/vite.svg")
async def vite_svg():
    return FileResponse("dist/vite.svg", media_type="image/svg+xml")

# React app routes - LAST
@app.get("/")
async def root():
    return FileResponse("dist/index.html", media_type="text/html")

@app.get("/{path:path}")
async def spa_catch_all(path: str):
    # Never catch assets or API
    if path.startswith(("api", "assets")):
        return {"error": "Not found"}
    
    # Serve React app
    return FileResponse("dist/index.html", media_type="text/html")

if __name__ == "__main__":
    print("🚀 Starting corrected server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)