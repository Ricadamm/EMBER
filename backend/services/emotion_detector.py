"""
Emotion and psychological manipulation detection.
Uses j-hartmann/emotion-english-distilroberta-base from HuggingFace.
Adds a manipulation index on top of raw emotion scores.
"""
import re
from typing import List, Tuple
from transformers import pipeline
from core.models import EmotionScore, ManipulationTactic

_emotion_pipeline = None

URGENCY_PATTERNS = [
    r"\b(immediate|urgent|asap|right now|right away|act now)\b",
    r"\bwithin \d+ (hour|minute|day)s?\b",
    r"\b(expire|expir(ing|es|ed)|deadline|last chance|final (notice|warning))\b",
    r"\bdo not (delay|wait|ignore)\b",
]
AUTHORITY_PATTERNS = [
    r"\b(bank|irs|fbi|cia|police|government|microsoft|apple|paypal|amazon)\b",
    r"\bofficially?\s+(notif|warn|alert)\b",
    r"\byour\s+(bank|account|records?)\s+has\s+been\b",
]
FEAR_PATTERNS = [
    r"\b(suspend|terminat|clos|block|restrict|limit|frozen?|delet)\w*\b.*\baccount\b",
    r"\blegal\s+(action|proceedings?|consequences?)\b",
    r"\bcriminal\s+(charges?|investigation|proceedings?)\b",
    r"\b(arrest|prosecut|law\s*suit)\b",
]
GREED_PATTERNS = [
    r"\b(won|win|winning|winner|selected|chosen|awarded)\b.*\b(\$[\d,]+|prize|reward)\b",
    r"\bfree\s+(gift|money|cash|prize|reward)\b",
    r"\bclaim\s+your\b",
    r"\b\$[\d,]+\s*(usd|dollars?)?\s*(unclaim|waiting|available)\b",
]
SCARCITY_PATTERNS = [
    r"\b(limited|only \d+ left|while (supplies|stocks?) last)\b",
    r"\bexclusive\s+offer\b",
    r"\b(first \d+|only \d+)\s+(customer|winner|people)\b",
]
CURIOSITY_PATTERNS = [
    r"\b(secret|hidden|they.{0,15}don.t want)\b",
    r"\b(shocking|you won.t believe|won.t believe)\b",
    r"\bwhat (they|he|she|the government) (is|are)?\s+(hiding|not telling)\b",
]


def _load_emotion_pipeline():
    global _emotion_pipeline
    if _emotion_pipeline is None:
        try:
            _emotion_pipeline = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None,
            )
        except Exception:
            _emotion_pipeline = "rule_based"
    return _emotion_pipeline


def _keyword_score(text: str, patterns: List[str]) -> float:
    text_lower = text.lower()
    hits = sum(1 for p in patterns if re.search(p, text_lower, re.IGNORECASE))
    return min(hits / max(len(patterns) * 0.4, 1), 1.0)


LABEL_MAP = {
    "anger": "Anger", "disgust": "Disgust", "fear": "Fear",
    "joy": "Excitement", "neutral": "Neutral", "sadness": "Sadness", "surprise": "Trust",
}


def detect_emotions(text: str) -> Tuple[List[EmotionScore], float]:
    ep = _load_emotion_pipeline()

    urgency_score = _keyword_score(text, URGENCY_PATTERNS)
    fear_score    = _keyword_score(text, FEAR_PATTERNS)

    if ep != "rule_based":
        try:
            raw = ep(text[:512])[0]
            model_scores = {LABEL_MAP.get(r["label"], r["label"]): r["score"] for r in raw}
            fear_score    = max(fear_score, model_scores.get("Fear", 0))
        except Exception:
            pass

    scores = [
        EmotionScore(emotion="Fear",             score=round(fear_score, 2)),
        EmotionScore(emotion="Urgency",          score=round(urgency_score, 2)),
        EmotionScore(emotion="Financial Pressure", score=round(_keyword_score(text, GREED_PATTERNS), 2)),
        EmotionScore(emotion="Excitement",       score=round(_keyword_score(text, CURIOSITY_PATTERNS) * 0.7 + urgency_score * 0.3, 2)),
        EmotionScore(emotion="Trust",            score=round(_keyword_score(text, AUTHORITY_PATTERNS), 2)),
        EmotionScore(emotion="Anger",            score=round(fear_score * 0.4, 2)),
    ]

    manipulation_index = min(
        (fear_score + urgency_score + _keyword_score(text, GREED_PATTERNS)) / 3 * 1.4,
        1.0,
    )
    return scores, round(manipulation_index, 2)


def detect_tactics(text: str) -> List[ManipulationTactic]:
    tactic_patterns = {
        "Urgency":   URGENCY_PATTERNS,
        "Authority": AUTHORITY_PATTERNS,
        "Fear":      FEAR_PATTERNS,
        "Greed":     GREED_PATTERNS,
        "Scarcity":  SCARCITY_PATTERNS,
        "Curiosity": CURIOSITY_PATTERNS,
    }
    tactics = []
    for tactic, patterns in tactic_patterns.items():
        score = _keyword_score(text, patterns)
        detected = score > 0.15
        evidence = None
        if detected:
            for p in patterns:
                m = re.search(p, text, re.IGNORECASE)
                if m:
                    evidence = f'"{m.group(0)}"'
                    break
        tactics.append(ManipulationTactic(tactic=tactic, detected=detected, evidence=evidence))
    return tactics
