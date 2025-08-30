#!/usr/bin/env python3

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn

print("🎯 Creating final working server...")

app = FastAPI(title="Creative Asset Management")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# API endpoints
@app.get("/api/health")
async def health():
    return {"status": "ok"}

@app.get("/api/entities")
async def get_entities():
    return [{"id": 1, "name": "Sample Entity"}]

# Mount assets FIRST - this is crucial for proper routing
frontend_dist = Path("frontend/dist")
assets_path = frontend_dist / "assets"

if assets_path.exists():
    print(f"✅ Mounting assets from: {assets_path}")
    app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")

# Handle React app routes
@app.get("/")
async def serve_app():
    return FileResponse(str(frontend_dist / "index.html"))

@app.get("/{path:path}")
async def catch_all(path: str):
    # Skip API paths
    if path.startswith("api"):
        return {"error": "Endpoint not found"}
    
    # Serve React for everything else
    return FileResponse(str(frontend_dist / "index.html"))

if __name__ == "__main__":
    print("🚀 Starting final server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)