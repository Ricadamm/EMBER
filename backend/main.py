"""
EMBER – Early Monitoring of Behavioral Exploitation Risks
FastAPI Backend — main entry point
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from routers import text_analysis, image_analysis, history
from core.config import settings

app = FastAPI(
    title="EMBER API",
    description="Early Monitoring of Behavioral Exploitation Risks — AI-powered threat detection",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(text_analysis.router, prefix="/api/v1/analyze", tags=["Analysis"])
app.include_router(image_analysis.router, prefix="/api/v1/image",  tags=["Deepfake"])
app.include_router(history.router,        prefix="/api/v1/history", tags=["History"])


@app.get("/health")
def health():
    return {"status": "online", "models": ["distilbert-phishing", "roberta-emotion", "efficientnet-deepfake"]}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
