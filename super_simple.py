from fastapi import FastAPI
from fastapi.responses import FileResponse, Response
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

@app.get("/api/health")
async def health():
    return {"status": "ok"}

@app.get("/assets/{filename}")
async def serve_assets(filename: str):
    file_path = Path(f"dist/assets/{filename}")
    if file_path.exists():
        if filename.endswith('.js'):
            with open(file_path, 'r') as f:
                content = f.read()
            return Response(content=content, media_type="text/javascript")
        elif filename.endswith('.css'):
            with open(file_path, 'r') as f:
                content = f.read()
            return Response(content=content, media_type="text/css")
    return {"error": "File not found"}

@app.get("/vite.svg")
async def vite_svg():
    return FileResponse("dist/vite.svg")

@app.get("/")
async def root():
    return FileResponse("dist/index.html")

@app.get("/{path:path}")
async def catch_all(path: str):
    if path.startswith("api"):
        return {"error": "Not found"}
    return FileResponse("dist/index.html")