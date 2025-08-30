import uvicorn
import os

if __name__ == "__main__":
    # Optimize for Autoscale: disable reload in production
    reload = os.getenv("ENVIRONMENT", "development") == "development"
    uvicorn.run("app.api:app", host="0.0.0.0", port=8000, reload=reload)