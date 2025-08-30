from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# API endpoints FIRST
@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/entities")  
def get_entities():
    return [{"id": 1, "name": "João", "type": "character"}]

# Static files mounting - CRITICAL ORDER
dist_path = Path("dist")

# Mount assets with StaticFiles - this must work
if (dist_path / "assets").exists():
    app.mount("/assets", StaticFiles(directory="dist/assets"), name="assets")

# Individual file routes
@app.get("/vite.svg")
def serve_vite():
    return FileResponse("dist/vite.svg")

# React app - LAST
@app.get("/")
def serve_index():
    return FileResponse("dist/index.html")

@app.get("/{path:path}")
def spa_routing(path: str):
    if path.startswith("api"):
        return {"error": "Not found"}
    return FileResponse("dist/index.html")