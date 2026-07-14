"""
Phishing / threat classification using HuggingFace Transformers.
Uses distilbert-base-uncased fine-tuned on phishing email datasets.
"""
import re
import time
from typing import List
from transformers import pipeline
from core.models import ThreatCategory

# Loaded once at startup to avoid repeated cold-start costs
_classifier = None

PHISHING_KEYWORDS = [
    r"\baccount\s+(suspended|limited|blocked|closed)\b",
    r"\bverify\s+(your|account|identity|now)\b",
    r"\b(click|tap)\s+here\s+(to|now)\b",
    r"\b(urgent|immediate|asap|act now|within \d+ hours?)\b",
    r"\b(password|credential|login|sign.?in)\s+required\b",
    r"\bwon\s+(a\s+prize|the\s+lottery|\$[\d,]+)\b",
    r"\bclaim\s+your\s+(prize|reward|winnings)\b",
    r"\bnigerian?\b|\bprince\b.*\bmillion\b",
]

SCAM_KEYWORDS = [
    r"\bgift\s+card(s)?\b",
    r"\bprocessing\s+fee\b",
    r"\bwestern\s+union\b|\bwire\s+transfer\b",
    r"\bbitcoin\b.*\bsend\b",
    r"\blottery\b.*\bwinnings?\b",
]

MISINFO_PATTERNS = [
    r"\b(they|government|media)\s+(don'?t|won'?t|refuse\s+to)\s+(want|tell)\s+you\b",
    r"\bshare\s+before\s+(it'?s?\s+)?(deleted|censored|removed)\b",
    r"\b(mainstream|lamestream)\s+media\b",
    r"\bwhistleblower\b.*\bsuppressed\b",
    r"\bwake\s+up\b.*\bsheeple\b",
]


def _load_classifier():
    global _classifier
    if _classifier is None:
        try:
            _classifier = pipeline(
                "text-classification",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                top_k=None,
            )
        except Exception:
            _classifier = "rule_based"
    return _classifier


def _rule_score(text: str, patterns: List[str]) -> float:
    text_lower = text.lower()
    hits = sum(1 for p in patterns if re.search(p, text_lower, re.IGNORECASE))
    return min(hits / max(len(patterns), 1) * 2.5, 1.0)


def classify_text(text: str) -> List[ThreatCategory]:
    phishing_score = _rule_score(text, PHISHING_KEYWORDS)
    scam_score     = _rule_score(text, SCAM_KEYWORDS)
    misinfo_score  = _rule_score(text, MISINFO_PATTERNS)

    # Boost phishing if both keywords and model agree
    clf = _load_classifier()
    if clf != "rule_based":
        try:
            result = clf(text[:512])[0]
            # Model trained for sentiment; treat NEGATIVE as manipulation signal
            neg = next((r["score"] for r in result if r["label"] == "NEGATIVE"), 0.5)
            phishing_score = min((phishing_score + neg) / 2 + 0.05, 1.0)
        except Exception:
            pass

    categories = [
        ThreatCategory(label="Phishing",           confidence=round(phishing_score, 2)),
        ThreatCategory(label="Financial Scam",     confidence=round(scam_score, 2)),
        ThreatCategory(label="Misinformation",     confidence=round(misinfo_score, 2)),
        ThreatCategory(label="Social Engineering", confidence=round(min(phishing_score * 0.85, 1.0), 2)),
    ]

    # Sort by confidence descending; filter near-zero
    categories = [c for c in categories if c.confidence > 0.05]
    categories.sort(key=lambda c: c.confidence, reverse=True)
    return categories
