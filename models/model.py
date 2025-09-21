# model.py
"""
Minimal model wrapper using Hugging Face Transformers.
This is a starting point — you should fine-tune a model for misinformation detection.
This example uses a distilBERT model fine-tuned for binary classification as a placeholder.

Functions:
  - predict(text: str) -> dict
"""

from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np


# Placeholder model name. For best results train/fine-tune on misinformation datasets.
MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"

# load once
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
model.eval()

LABEL_MAP = {
    0: "Unreliable",  # placeholder mapping
    1: "Reliable"
}

def softmax(logits):
    exps = np.exp(logits - np.max(logits))
    return exps / exps.sum(axis=-1, keepdims=True)

def compute_credibility_from_probs(probs):
    """
    Simple mapping from model class probabilities to a credibility score (0..1).
    This is naive: better mapping should combine ensembles, source reputation, heuristics, and calibration.
    """
    # If class 1 is "Reliable", use its probability directly
    return float(probs[1])

def explanation_from_text_and_probs(text, probs):
    """
    Lightweight heuristic explanation generator. Replace with LIME/SHAP or a more robust explainer later.
    """
    reasons = []
    if len(text) < 200:
        reasons.append("Short content: short items are harder to verify.")
    uppercase_frac = sum(1 for c in text if c.isupper()) / max(1, len(text))
    if uppercase_frac > 0.05:
        reasons.append("Unusual capitalization patterns detected.")
    if "click here" in text.lower() or "read more" in text.lower():
        reasons.append("Promotional or clickbait-like phrases found.")
    # include model confidence info
    reasons.append(f"Model predicts '{LABEL_MAP[int(np.argmax(probs))]}' with probability {float(np.max(probs)):.2f}.")
    return " ".join(reasons)

def predict(text: str):
    """
    Run inference on a single text input.

    Returns a dict like:
    {
      "credibility_score": 0.85,
      "prediction_label": "Reliable",
      "explanation": "Short explanation",
      "confidence": 0.92,
      "evidence": ["optional snippet1"]
    }
    """
    if not text:
        return {
            "credibility_score": 0.0,
            "prediction_label": "Unknown",
            "explanation": "No text provided",
            "confidence": 0.0
        }

    # basic preprocessing: trim, limit length to some chars to avoid huge tokenization
    cleaned = text.strip()
    # You might want to split into sentences and analyze top-K sentences instead.
    encoded = tokenizer(
        cleaned,
        truncation=True,
        max_length=512,
        padding="max_length",
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**encoded)
        logits = outputs.logits.cpu().numpy()[0]
        probs = softmax(logits)

    pred_idx = int(np.argmax(probs))
    label = LABEL_MAP.get(pred_idx, "Unknown")
    confidence = float(np.max(probs))

    credibility_score = compute_credibility_from_probs(probs)
    explanation = explanation_from_text_and_probs(cleaned, probs)

    # Evidence: pick top-2 sentences (naive)
    sentences = [s.strip() for s in cleaned.split('.') if s.strip()]
    evidence = sentences[:2]

    return {
        "credibility_score": round(credibility_score, 4),
        "prediction_label": label,
        "explanation": explanation,
        "confidence": round(confidence, 4),
        "evidence": evidence
    }
