"""
LärmWächter — ML-basierter Classifier (TASK-0603)

Lädt das trainierte Modell aus ml/model.pkl falls vorhanden.
Fällt automatisch auf den regelbasierten Classifier zurück.

Verwendung:
    from app.services.ml_classifier import classify_best

    cls, conf, source = classify_best(features)
    # source: "ml" | "rules"
"""

from __future__ import annotations

import pickle
from pathlib import Path

_MODEL_PATH = Path(__file__).resolve().parents[4] / "ml" / "model.pkl"
_MIN_CONFIDENCE = 0.45

_cache: dict | None = None
_cache_loaded = False


def _load() -> dict | None:
    global _cache, _cache_loaded
    if _cache_loaded:
        return _cache
    _cache_loaded = True
    if _MODEL_PATH.exists():
        try:
            with open(_MODEL_PATH, "rb") as f:
                _cache = pickle.load(f)
        except Exception:
            _cache = None
    return _cache


def classify_ml(features: dict) -> tuple[str, float] | None:
    """ML-Classifier. Gibt (class, confidence) zurück oder None wenn kein Modell."""
    pkg = _load()
    if pkg is None:
        return None

    model = pkg["model"]
    keys  = pkg["feature_keys"]
    X = [[features.get(k, 0.0) for k in keys]]

    cls  = model.predict(X)[0]
    conf = round(float(max(model.predict_proba(X)[0])), 2)

    if conf < _MIN_CONFIDENCE:
        return "unknown", conf
    return cls, conf


def classify_best(features: dict) -> tuple[str, float, str]:
    """
    Versucht ML-Classifier, fällt auf Regel-Classifier zurück.

    Returns:
        (predicted_class, confidence, source)
        source: "ml" | "rules"
    """
    from app.services.classifier import classify as classify_rules

    ml_result = classify_ml(features)
    if ml_result is not None:
        cls, conf = ml_result
        return cls, conf, "ml"

    cls, conf = classify_rules(features)
    return cls, conf, "rules"
