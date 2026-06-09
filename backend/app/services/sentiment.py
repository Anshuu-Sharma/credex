import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Fallback dictionaries
POSITIVE_WORDS = {"growth", "profit", "strong", "increase", "upgrade", "positive", "expansion", "improved", "robust", "stable", "healthy", "surplus", "outperform", "recovery", "bullish"}
NEGATIVE_WORDS = {"loss", "decline", "weak", "decrease", "downgrade", "negative", "default", "fraud", "lawsuit", "penalty", "risk", "debt", "npa", "stress", "concern", "adverse", "deteriorat"}

finbert_pipeline = None
try:
    from transformers import pipeline
    # Load ProsusAI/finbert. This model returns labels: positive, negative, neutral
    finbert_pipeline = pipeline("sentiment-analysis", model="ProsusAI/finbert")
    logger.info("Successfully loaded ProsusAI/finbert model.")
except Exception as e:
    logger.warning(f"Failed to load ProsusAI/finbert. Falling back to dictionary method. Error: {e}")

def _dictionary_sentiment(text: str) -> Dict[str, Any]:
    words = text.lower().split()
    pos_count = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_count = sum(1 for w in words if w in NEGATIVE_WORDS)
    total = pos_count + neg_count

    if total == 0:
        return {"score": 0.0, "label": "neutral", "confidence": 0.5}

    score = (pos_count - neg_count) / total

    if score > 0.2:
        label = "positive"
    elif score < -0.2:
        label = "negative"
    else:
        label = "neutral"

    confidence = min(abs(score) + 0.5, 1.0)
    return {"score": round(score, 3), "label": label, "confidence": round(confidence, 3)}

def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Analyze sentiment of financial text using FinBERT or fallback."""
    if not text or len(text.strip()) == 0:
        return {"score": 0.0, "label": "neutral", "confidence": 0.5}

    if finbert_pipeline:
        try:
            # FinBERT usually handles up to 512 tokens. We pass a truncated string.
            result = finbert_pipeline(text[:2000], truncation=True, max_length=512)[0] 
            label = result["label"]
            score_val = result["score"]
            # Convert to our format (-1 to 1)
            numeric_score = 0.0
            if label == "positive": numeric_score = score_val
            elif label == "negative": numeric_score = -score_val
            return {
                "score": round(numeric_score, 3), 
                "label": label, 
                "confidence": round(score_val, 3)
            }
        except Exception as e:
            logger.error(f"FinBERT inference failed: {e}. Using fallback.")
            
    return _dictionary_sentiment(text)
