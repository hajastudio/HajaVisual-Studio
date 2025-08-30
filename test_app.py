#!/usr/bin/env python3
from fastapi import FastAPI
from fastapi.responses import Response
from pathlib import Path

app = FastAPI()

@app.get("/api/health")
def health():
    return {"status": "working", "test": "direct"}

@app.get("/assets/{filename}")
def serve_asset(filename: str):
    file_path = Path(f"dist/assets/{filename}")
    
    if not file_path.exists():
        return {"error": f"File {filename} not found at {file_path}"}
    
    # Read and serve the file directly
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if filename.endswith('.js'):
        return Response(content=content, media_type="application/javascript")
    elif filename.endswith('.css'):
        return Response(content=content, media_type="text/css")
    else:
        return Response(content=content)

@app.get("/")
def root():
    html_path = Path("dist/index.html")
    if html_path.exists():
        with open(html_path, 'r') as f:
            content = f.read()
        return Response(content=content, media_type="text/html")
    return {"error": "index.html not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)