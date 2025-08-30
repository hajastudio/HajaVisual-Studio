from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FastAPI React Template", version="1.0.0")

# CORS configuration for Replit
origins = [
    "http://localhost:5173",
    "https://*.replit.dev",
    "https://*.repl.co",
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Sample data for testing
todos = [
    {
        "id": "1",
        "item": "Read a book."
    },
    {
        "id": "2", 
        "item": "Cycle around town."
    }
]

@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {"message": "Welcome to your FastAPI + React app!"}

@app.get("/api/health", tags=["health"])
async def health_check():
    return {"status": "healthy"}

@app.get("/api/todos", tags=["todos"])
async def get_todos() -> dict:
    return {"data": todos}