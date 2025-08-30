from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles  
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/api/health")
def health():
    return {"status": "healthy"}

# Mount static files
app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")

@app.get("/")
def root():
    return FileResponse("frontend/dist/index.html")

@app.get("/{path:path}")  
def spa(path: str):
    if path.startswith("api"):
        return {"error": "Not found"}
    return FileResponse("frontend/dist/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)