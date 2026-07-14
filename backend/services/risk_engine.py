"""
Risk Fusion Engine — combines all signal scores into a 0–100 risk index
with explainability output.

Formula:
  Risk = 0.30 × phishing_prob
       + 0.20 × emotion_manipulation_index
       + 0.25 × (1 - source_credibility)
       + 0.25 × deepfake_confidence   [0 if no image]
"""
import re
import uuid
from typing import List, Optional
from core.models import (
    RiskLevel, SignalWeights, ExplanationItem, AnalysisResponse,
    ThreatCategory, EmotionScore, ManipulationTactic, ContentType
)

TRUSTED_DOMAINS = {
    "paypal.com", "google.com", "microsoft.com", "apple.com",
    "amazon.com", "facebook.com", "twitter.com", "linkedin.com",
    "gov.uk", ".gov", ".edu",
}

SUSPICIOUS_URL_PATTERNS = [
    r"https?://[^\s]*[0O](?=[a-z])",   # 0/O swap (pay0al, payOal)
    r"https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",  # bare IP
    r"https?://[^\s]+-secure-[^\s]+\.",  # fake security subdomains
    r"https?://[^\s]+\.tk\b|\.ml\b|\.ga\b|\.cf\b",    # free TLDs abused for phishing
    r"bit\.ly|tinyurl|t\.co/[^\s]+\b",               # URL shorteners
]


def estimate_source_credibility(text: str) -> float:
    """Heuristic source credibility score (0=untrustworthy, 1=trusted)."""
    text_lower = text.lower()

    # Contains known legitimate domains?
    trusted_hit = any(d in text_lower for d in TRUSTED_DOMAINS)

    # Contains suspicious URLs?
    suspicious_urls = sum(
        1 for p in SUSPICIOUS_URL_PATTERNS if re.search(p, text, re.IGNORECASE)
    )

    # Sender mismatch heuristic (claimed brand ≠ domain)
    brand_mismatch = bool(
        re.search(r"\b(paypal|microsoft|apple|amazon|bank)\b", text, re.IGNORECASE)
        and re.search(r"@(?!paypal|microsoft|apple|amazon)[a-z0-9-]+\.[a-z]{2,}", text, re.IGNORECASE)
    )

    credibility = 0.5
    if trusted_hit and not brand_mismatch:
        credibility = 0.8
    if suspicious_urls:
        credibility -= suspicious_urls * 0.25
    if brand_mismatch:
        credibility -= 0.4

    return round(max(min(credibility, 1.0), 0.0), 2)


def _risk_level(score: int) -> RiskLevel:
    if score < 20:  return RiskLevel.safe
    if score < 40:  return RiskLevel.low
    if score < 60:  return RiskLevel.medium
    if score < 75:  return RiskLevel.high
    return RiskLevel.critical


def _build_explanations(
    text: str,
    threat_categories: List[ThreatCategory],
    tactics: List[ManipulationTactic],
    credibility: float,
    deepfake_conf: Optional[float],
) -> List[ExplanationItem]:
    items: List[ExplanationItem] = []

    top = threat_categories[0] if threat_categories else None
    if top and top.confidence > 0.5:
        items.append(ExplanationItem(
            severity="high",
            description=f"Content classified as {top.label} with {int(top.confidence*100)}% confidence"
        ))

    detected_tactics = [t.tactic for t in tactics if t.detected]
    if detected_tactics:
        items.append(ExplanationItem(
            severity="high",
            description=f"Psychological manipulation tactics detected: {', '.join(detected_tactics)}"
        ))

    if credibility < 0.3:
        items.append(ExplanationItem(
            severity="high",
            description="Sender domain does not match the claimed organization (impersonation indicator)"
        ))
        if any(re.search(p, text, re.IGNORECASE) for p in SUSPICIOUS_URL_PATTERNS):
            items.append(ExplanationItem(
                severity="high",
                description="Suspicious URL detected — possible lookalike domain or bare IP address"
            ))

    if re.search(r"\b(password|credential|ssn|social security|bank account|credit card)\b", text, re.IGNORECASE):
        items.append(ExplanationItem(
            severity="high",
            description="Requests sensitive credentials or personal financial information"
        ))

    if deepfake_conf and deepfake_conf > 0.6:
        items.append(ExplanationItem(
            severity="high",
            description=f"Attached image shows AI-generation artifacts ({int(deepfake_conf*100)}% deepfake confidence)"
        ))

    return items


def _build_recommendations(risk_level: RiskLevel, tactics: List[ManipulationTactic]) -> List[str]:
    recs = []
    if risk_level in (RiskLevel.high, RiskLevel.critical):
        recs += [
            "Do not click any links — navigate to the official site by typing the URL directly",
            "Verify the sender through official contact details from the organization's real website",
            "Report this message as phishing to your email provider",
        ]
        if any(t.tactic == "Authority" and t.detected for t in tactics):
            recs.append("Organizations never ask for credentials, OTPs, or passwords via email")
        recs.append("If you already provided credentials, change your password and enable 2FA immediately")
    elif risk_level == RiskLevel.medium:
        recs += [
            "Proceed with caution — verify the sender identity before taking any action",
            "Do not provide personal information until the source is verified",
            "Fact-check claims using trusted news sources (AFP, Reuters, Snopes)",
        ]
    else:
        recs.append("Content appears safe — continue normal usage")
    return recs


def compute_risk(
    text: str,
    threat_categories: List[ThreatCategory],
    manipulation_index: float,
    tactics: List[ManipulationTactic],
    deepfake_conf: Optional[float],
    content_type: ContentType,
    processing_time_ms: int,
) -> AnalysisResponse:
    phishing_prob  = threat_categories[0].confidence if threat_categories else 0.0
    source_cred    = estimate_source_credibility(text)
    df_conf        = deepfake_conf or 0.0

    raw = (
        0.30 * phishing_prob
        + 0.20 * manipulation_index
        + 0.25 * (1 - source_cred)
        + 0.25 * df_conf
    )
    score = int(min(max(raw * 100, 0), 100))
    level = _risk_level(score)

    explanations = _build_explanations(text, threat_categories, tactics, source_cred, deepfake_conf)
    recommendations = _build_recommendations(level, tactics)

    return AnalysisResponse(
        scan_id=str(uuid.uuid4()),
        content_type=content_type,
        risk_score=score,
        risk_level=level,
        threat_categories=threat_categories,
        emotions=[],  # filled by caller
        manipulation_tactics=tactics,
        signal_weights=SignalWeights(
            phishing_probability=round(phishing_prob, 2),
            emotion_manipulation_index=round(manipulation_index, 2),
            source_credibility=round(source_cred, 2),
            deepfake_confidence=deepfake_conf,
        ),
        explanations=explanations,
        recommendations=recommendations,
        processing_time_ms=processing_time_ms,
    )
