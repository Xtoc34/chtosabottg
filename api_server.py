"""Простой FastAPI сервер для health check"""
from fastapi import FastAPI

app = FastAPI(title="chtosabot-api", description="Telegram bot API health check")

@app.get("/")
def read_root():
    """Корневой endpoint"""
    return {"status": "ok", "service": "chtosabot"}

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "chtosabot"}

@app.get("/ping")
def ping():
    """Ping endpoint"""
    return {"ping": "pong"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000, log_level="warning")
