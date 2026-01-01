from fastapi import FastAPI
from app.api.extract import router

app = FastAPI(title="OCR API with Ollama")

app.include_router(router)
