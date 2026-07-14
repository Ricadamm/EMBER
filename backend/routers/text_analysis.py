"""Text analysis router — POST /api/v1/analyze/text"""
import time
from fastapi import APIRouter, HTTPException
from core.models import TextAnalysisRequest, AnalysisResponse
from services.text_classifier import classify_text
from services.emotion_detector import detect_emotions, detect_tactics
from services.risk_engine import compute_risk

router = APIRouter()


@router.post("/text", response_model=AnalysisResponse)
async def analyze_text(request: TextAnalysisRequest):
    if len(request.content.strip()) < 10:
        raise HTTPException(status_code=422, detail="Content too short to analyze")

    t0 = time.perf_counter()

    threat_categories  = classify_text(request.content)
    emotions, manip_idx = detect_emotions(request.content)
    tactics            = detect_tactics(request.content)

    result = compute_risk(
        text=request.content,
        threat_categories=threat_categories,
        manipulation_index=manip_idx,
        tactics=tactics,
        deepfake_conf=None,
        content_type=request.content_type,
        processing_time_ms=int((time.perf_counter() - t0) * 1000),
    )
    result.emotions = emotions
    return result
