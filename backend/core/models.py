"""Pydantic request/response models for EMBER API."""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class ContentType(str, Enum):
    email   = "email"
    chat    = "chat"
    news    = "news"
    image   = "image"


class RiskLevel(str, Enum):
    safe     = "safe"
    low      = "low"
    medium   = "medium"
    high     = "high"
    critical = "critical"


# ── Request ────────────────────────────────────────────────────
class TextAnalysisRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=50_000)
    content_type: ContentType = ContentType.email


# ── Sub-results ───────────────────────────────────────────────
class ThreatCategory(BaseModel):
    label: str
    confidence: float  # 0–1


class EmotionScore(BaseModel):
    emotion: str
    score: float  # 0–1


class ManipulationTactic(BaseModel):
    tactic: str
    detected: bool
    evidence: Optional[str] = None


class SignalWeights(BaseModel):
    phishing_probability: float
    emotion_manipulation_index: float
    source_credibility: float       # 0–1, higher = more credible
    deepfake_confidence: Optional[float] = None


class ExplanationItem(BaseModel):
    severity: str  # "high" | "medium" | "low"
    description: str


# ── Main response ─────────────────────────────────────────────
class AnalysisResponse(BaseModel):
    scan_id: str
    content_type: ContentType
    risk_score: int = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    threat_categories: List[ThreatCategory]
    emotions: List[EmotionScore]
    manipulation_tactics: List[ManipulationTactic]
    signal_weights: SignalWeights
    explanations: List[ExplanationItem]
    recommendations: List[str]
    processing_time_ms: int


class DeepfakeResponse(BaseModel):
    scan_id: str
    verdict: str          # "real" | "ai_generated"
    confidence: float     # 0–1
    risk_score: int
    risk_level: RiskLevel
    artifacts_detected: List[str]
    recommendations: List[str]
