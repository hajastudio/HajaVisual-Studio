from fastapi import FastAPI
from fastapi.responses import Response

app = FastAPI()

@app.get("/test")
def test():
    return {"message": "Server works!"}

@app.get("/")
def root():
    return Response("""
    <!DOCTYPE html>
    <html>
    <head><title>Test App</title></head>
    <body>
        <h1>Test Working!</h1>
        <p id="status">Testing...</p>
        <script>
            fetch('/test')
                .then(r => r.json())
                .then(d => {
                    document.getElementById('status').textContent = d.message;
                });
        </script>
    </body>
    </html>
    """, media_type="text/html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)