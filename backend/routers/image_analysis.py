"""Image / deepfake analysis router — POST /api/v1/image/deepfake"""
import time
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from core.models import DeepfakeResponse, RiskLevel
from services.deepfake_detector import analyze_image

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("/deepfake", response_model=DeepfakeResponse)
async def analyze_deepfake(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail=f"Unsupported image type: {file.content_type}")

    image_bytes = await file.read()
    if len(image_bytes) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Image exceeds 10 MB limit")

    verdict, confidence, artifacts = analyze_image(image_bytes)

    risk_score = int(confidence * 100)
    if risk_score < 20:
        level = RiskLevel.safe
    elif risk_score < 50:
        level = RiskLevel.medium
    elif risk_score < 75:
        level = RiskLevel.high
    else:
        level = RiskLevel.critical

    recommendations = []
    if verdict == "ai_generated":
        recommendations = [
            "This image shows signs of AI generation — do not use it as evidence",
            "Perform a reverse image search to find the original source",
            "Report to the platform if this image is being used to deceive",
        ]
    else:
        recommendations = ["Image analysis indicates likely authentic content"]

    return DeepfakeResponse(
        scan_id=str(uuid.uuid4()),
        verdict=verdict,
        confidence=round(confidence, 2),
        risk_score=risk_score,
        risk_level=level,
        artifacts_detected=artifacts,
        recommendations=recommendations,
    )
