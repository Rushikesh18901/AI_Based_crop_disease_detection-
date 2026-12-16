# ============================================================
# Prediction Confidence & Uncertainty Analysis Module
# ============================================================
# Techniques: Softmax Probability Analysis, Shannon Entropy,
#             Confidence Thresholding
#
# These are model-level probability measurements, NOT
# scientifically calibrated confidence guarantees.
#
# Thresholds below are initial project defaults, not
# scientifically established universal limits.
# ============================================================

import numpy as np
import json

# ── Configurable thresholds ──────────────────────────────────────────────────
# Confidence thresholding (based on top-class softmax probability)
CONFIDENCE_HIGH_THRESHOLD = 0.80   # >= 80% → High confidence
CONFIDENCE_MID_THRESHOLD  = 0.60   # >= 60% → Moderate confidence
                                    # <  60% → Low confidence

# Uncertainty thresholding (based on normalised Shannon entropy)
ENTROPY_LOW_THRESHOLD  = 0.30      # 0.00 – 0.30 → Low uncertainty
ENTROPY_MID_THRESHOLD  = 0.60      # 0.30 – 0.60 → Moderate uncertainty
                                    # 0.60 – 1.00 → High uncertainty

# Number of top classes to display in the probability distribution
TOP_K = 3


# ── Load label mapping ───────────────────────────────────────────────────────
def _load_class_names(label_mapping_path: str = "models/label_mapping.json") -> dict:
    """Return {index: label_string} mapping."""
    try:
        with open(label_mapping_path, "r") as f:
            mapping = json.load(f)
        # mapping is {label: index}; invert it
        return {v: k for k, v in mapping.items()}
    except Exception:
        return {}


_class_names: dict = _load_class_names()


# ── Validation helper ────────────────────────────────────────────────────────
def _validate_probs(probs: np.ndarray) -> bool:
    """Return True only when probs is a finite, non-empty 1-D array."""
    if probs is None or probs.ndim != 1 or probs.size == 0:
        return False
    if not np.all(np.isfinite(probs)):
        return False
    if np.sum(probs) <= 0:
        return False
    return True


# ── Technique 1: Softmax Probability Analysis ────────────────────────────────
def get_top_k_predictions(probs: np.ndarray, k: int = TOP_K) -> list[dict]:
    """
    Return a list of the top-k predicted classes with their probabilities.

    Each element is:
        {"label": str, "class_key": str, "probability": float, "percentage": float}

    Labels are formatted for display (underscores → spaces, title-cased).
    The raw class key from label_mapping is preserved as "class_key".
    """
    if not _validate_probs(probs):
        return []

    k = min(k, len(probs))
    top_indices = np.argsort(probs)[::-1][:k]

    results = []
    for idx in top_indices:
        raw_key = _class_names.get(int(idx), f"Class {idx}")
        # Strip the plant prefix (everything before "___") for the display label
        if "___" in raw_key:
            plant_part, disease_part = raw_key.split("___", 1)
            display_label = f"{disease_part.replace('_', ' ').title()} ({plant_part})"
        else:
            display_label = raw_key.replace("_", " ").title()

        results.append(
            {
                "label":       display_label,
                "class_key":   raw_key,
                "probability": float(probs[idx]),
                "percentage":  float(probs[idx]) * 100.0,
            }
        )

    return results


# ── Technique 2: Shannon Entropy-Based Uncertainty Analysis ──────────────────
def calculate_entropy(probs: np.ndarray) -> dict:
    """
    Calculate Shannon entropy and normalised entropy for the probability
    distribution.

    Returns a dict with keys:
        entropy           – H(P) = -Σ P(i) * log(P(i))
        normalised_entropy – H(P) / log(N)
        uncertainty_pct   – normalised_entropy * 100
        uncertainty_level – "Low" | "Moderate" | "High"
        n_classes         – number of classes used

    Zero probabilities are masked out safely (0 * log(0) → 0).
    """
    if not _validate_probs(probs):
        return {
            "entropy":            None,
            "normalised_entropy": None,
            "uncertainty_pct":    None,
            "uncertainty_level":  "Unknown",
            "n_classes":          0,
        }

    n = len(probs)

    # Mask zeros to avoid log(0); the limit of p*log(p) as p→0 is 0
    safe_probs = np.where(probs > 0, probs, 1e-15)

    # Shannon entropy (nats, then we normalise so units don't matter)
    entropy = -float(np.sum(safe_probs * np.log(safe_probs)))

    # Normalise by log(N) to get a value in [0, 1]
    max_entropy = float(np.log(n))
    if max_entropy <= 0:
        normalised = 0.0
    else:
        normalised = min(entropy / max_entropy, 1.0)

    # Categorise
    if normalised <= ENTROPY_LOW_THRESHOLD:
        level = "Low"
    elif normalised <= ENTROPY_MID_THRESHOLD:
        level = "Moderate"
    else:
        level = "High"

    return {
        "entropy":            round(entropy, 6),
        "normalised_entropy": round(normalised, 6),
        "uncertainty_pct":    round(normalised * 100, 2),
        "uncertainty_level":  level,
        "n_classes":          n,
    }


# ── Technique 3: Confidence Thresholding ─────────────────────────────────────
def get_confidence_status(top_probability: float) -> dict:
    """
    Categorise the highest-class probability into a confidence level and
    return display information.

    Args:
        top_probability: the highest softmax probability (0.0 – 1.0)

    Returns a dict with keys:
        probability       – raw float
        percentage        – float (0–100)
        level             – "High" | "Moderate" | "Low"
        is_low_confidence – bool (True when level is "Low")
        message           – short user-facing description
        guidance          – detailed guidance string
    """
    pct = float(top_probability) * 100.0

    if top_probability >= CONFIDENCE_HIGH_THRESHOLD:
        level     = "High"
        message   = "The model has a clear preference for the predicted disease class."
        guidance  = (
            "High model confidence. The predicted disease class received a strong "
            "probability score. Review the detection result and proceed with the "
            "recommended treatment plan."
        )
        is_low    = False

    elif top_probability >= CONFIDENCE_MID_THRESHOLD:
        level     = "Moderate"
        message   = "The model shows some uncertainty. Please inspect the leaf image carefully."
        guidance  = (
            "Moderate model confidence. The predicted class is likely correct, but "
            "there is meaningful probability assigned to other classes. Consider "
            "re-uploading a clearer, well-lit image of the affected leaf area for "
            "confirmation."
        )
        is_low    = False

    else:
        level     = "Low"
        message   = "The model is uncertain about this image. Please upload a clearer image with the leaf properly visible."
        guidance  = (
            "Low model confidence. The model could not confidently distinguish "
            "between disease classes. This may be due to poor image quality, "
            "unusual lighting, or the image not containing a clearly visible leaf. "
            "Please upload a well-lit, focused photograph of the affected leaf."
        )
        is_low    = True

    return {
        "probability":       float(top_probability),
        "percentage":        round(pct, 1),
        "level":             level,
        "is_low_confidence": is_low,
        "message":           message,
        "guidance":          guidance,
    }


# ── Combined reliability summary ─────────────────────────────────────────────
def get_reliability_summary(confidence_status: dict, entropy_result: dict) -> dict:
    """
    Combine confidence and uncertainty into a single descriptive reliability
    summary.  This is a descriptive combination, NOT a separate statistical
    reliability guarantee.

    Returns a dict with keys:
        summary_level – "High" | "Moderate" | "Low"
        summary_text  – human-readable one-liner
        color_hint    – "green" | "amber" | "red"  (for UI styling)
    """
    conf_level    = confidence_status.get("level", "Low")
    entropy_level = entropy_result.get("uncertainty_level", "High")

    # Simple majority-vote combination
    score = 0
    if conf_level == "High":
        score += 2
    elif conf_level == "Moderate":
        score += 1

    if entropy_level == "Low":
        score += 2
    elif entropy_level == "Moderate":
        score += 1

    if score >= 3:
        level      = "High"
        text       = "High confidence · Low uncertainty"
        color_hint = "green"
    elif score >= 1:
        level      = "Moderate"
        text       = "Moderate confidence · Moderate uncertainty"
        color_hint = "amber"
    else:
        level      = "Low"
        text       = "Low confidence · High uncertainty"
        color_hint = "red"

    return {
        "summary_level": level,
        "summary_text":  text,
        "color_hint":    color_hint,
    }


# ── Convenience: run all analyses in one call ─────────────────────────────────
def analyse_prediction(probs: np.ndarray) -> dict:
    """
    Run all three techniques and return a single consolidated result dict.

    Args:
        probs: 1-D numpy array of softmax probabilities for all classes.

    Returns:
        {
            "top_k":             list[dict]  – top-k class predictions
            "entropy":           dict        – Shannon entropy results
            "confidence":        dict        – confidence thresholding results
            "reliability":       dict        – combined reliability summary
            "valid":             bool        – False if probs are invalid
        }
    """
    if not _validate_probs(probs):
        return {
            "top_k":       [],
            "entropy":     {"uncertainty_level": "Unknown"},
            "confidence":  {"level": "Unknown", "is_low_confidence": True,
                            "message": "Prediction data unavailable.",
                            "guidance": "", "percentage": 0.0},
            "reliability": {"summary_level": "Low",
                            "summary_text":  "Prediction data unavailable.",
                            "color_hint":    "red"},
            "valid":       False,
        }

    top_k      = get_top_k_predictions(probs)
    top_prob   = float(np.max(probs))
    confidence = get_confidence_status(top_prob)
    entropy    = calculate_entropy(probs)
    reliability = get_reliability_summary(confidence, entropy)

    return {
        "top_k":       top_k,
        "entropy":     entropy,
        "confidence":  confidence,
        "reliability": reliability,
        "valid":       True,
    }
