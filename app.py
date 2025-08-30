from fastapi import FastAPI
from fastapi.responses import Response
from pathlib import Path

app = FastAPI()

@app.get("/api/health")
def health():
    return {"status": "healthy"}

# SERVE ASSETS FIRST - before any catch-all
@app.get("/assets/{filename}")
def serve_assets(filename: str):
    file_path = Path(f"dist/assets/{filename}")
    
    if not file_path.exists():
        return Response("File not found", status_code=404)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if filename.endswith('.js'):
        return Response(content=content, media_type="application/javascript")
    elif filename.endswith('.css'):
        return Response(content=content, media_type="text/css")
    
    return Response(content=content)

@app.get("/")
def root():
    with open("dist/index.html", 'r') as f:
        return Response(content=f.read(), media_type="text/html")

# Catch-all LAST - and exclude assets specifically  
@app.get("/{path:path}")
def spa(path: str):
    # NEVER catch assets or api
    if path.startswith(("api", "assets")):
        return Response("Not found", status_code=404)
    
    with open("dist/index.html", 'r') as f:
        return Response(content=f.read(), media_type="text/html")