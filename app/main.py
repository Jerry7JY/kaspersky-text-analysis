# app/main.py
from fastapi import FastAPI
from app.api.endpoints import router
import os
from app.core.config import settings
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)

app = FastAPI(title="Text Analysis API")
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)