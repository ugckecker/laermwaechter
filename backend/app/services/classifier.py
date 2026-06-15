"""
LärmWächter — Regelbasierter Classifier (Phase 5, TASK-0503)

Klassifiziert Lärm-Events anhand von Features aus extract_features().
Gibt (predicted_class, confidence) zurück.

Klassen:
    auto, poser_engine_rev, bus, garbage_truck, street_cleaner,
    humans, music_event, construction, birds, unknown

Eingabe-Features (alle von extract_features() geliefert):
    db_max, db_avg, impulsiveness, duration_s, hour, daytime
"""

from __future__ import annotations

# Mindest-Confidence damit eine Klasse gewählt wird (sonst → unknown)
MIN_CONFIDENCE = 0.45


def classify(features: dict) -> tuple[str, float]:
    """
    Regelbasierte Klassifikation eines Events.

    Returns:
        (predicted_class, confidence)  confidence in [0, 1]
    """
    db_max       = features.get("db_max", 0.0)
    db_avg       = features.get("db_avg", 0.0)
    imp          = features.get("impulsiveness", db_max - db_avg)
    dur          = features.get("duration_s", 0.0)
    hour         = features.get("hour", 12)
    daytime      = features.get("daytime", "day")

    scores: dict[str, float] = {}

    # ── Poser / Motor-Aufheulen ───────────────────────────────────────────────
    # Kurz, sehr impulsiv, hoher Pegel
    if imp > 14 and db_max > 80 and dur < 6:
        scores["poser_engine_rev"] = _score(imp, 14, 25, 0.65, 0.90)

    # ── Auto (einzelnes Vorbeifahren) ─────────────────────────────────────────
    # Kurz-mittel, mäßig impulsiv, mittlerer Pegel
    if dur < 8 and 60 < db_max < 84 and 5 < imp <= 18:
        scores["auto"] = _score(dur, 1, 6, 0.55, 0.78)

    # ── Bus ───────────────────────────────────────────────────────────────────
    # Länger, anhaltend (geringe Impulsivität), tagsüber
    if 5 < dur < 35 and 65 < db_max < 88 and imp < 12 and daytime in ("morning", "day", "evening"):
        scores["bus"] = _score(dur, 5, 25, 0.58, 0.76)

    # ── Kehrichtwagen ─────────────────────────────────────────────────────────
    # Lang, wechselhaft (mittlere Impulsivität), früh morgens
    if dur > 15 and db_max > 70 and daytime in ("morning", "night"):
        scores["garbage_truck"] = _score(db_max, 70, 90, 0.60, 0.80)

    # ── Strassenkehrmaschine ──────────────────────────────────────────────────
    # Sehr lang, gleichmässig, tiefe Nachtstunden (nicht Abendstunden mit Musik)
    if dur > 30 and imp < 8 and 55 < db_avg < 63 and hour < 6:
        scores["street_cleaner"] = _score(dur, 30, 120, 0.58, 0.75)

    # ── Menschen (Stimmen, Menschenmenge) ────────────────────────────────────
    # Moderater Pegel, keine extremen Ausschläge; Untergrenze damit Rauschen/Vögel nicht matchen
    if 56 < db_max < 72 and 50 < db_avg < 65 and imp < 12 and dur < 30:
        scores["humans"] = _score(70 - db_max, 0, 20, 0.50, 0.70)

    # ── Musik-Event / Open-Air ────────────────────────────────────────────────
    # Sehr lang, anhaltend, abends/nachts
    if dur > 60 and imp < 10 and db_avg > 58 and daytime in ("evening", "night"):
        scores["music_event"] = _score(dur, 60, 600, 0.60, 0.82)

    # ── Baustelle ─────────────────────────────────────────────────────────────
    # Lang, variabel, tagsüber Werktag-Stunden
    if dur > 20 and db_max > 72 and daytime == "day":
        base = 0.62
        if imp > 8:
            base += 0.08  # Hammerschläge, impulsiver Baulärm
        scores["construction"] = min(base, 0.85)

    # ── Vögel ─────────────────────────────────────────────────────────────────
    # Leise, kurz, morgens — höherer Score als humans bei sehr tiefem Pegel
    if db_max < 62 and dur < 15 and daytime in ("morning", "day"):
        scores["birds"] = _score(62 - db_max, 0, 27, 0.52, 0.75)

    # ── Auswertung ────────────────────────────────────────────────────────────
    if not scores:
        return "unknown", 0.30

    best_class = max(scores, key=lambda k: scores[k])
    best_score = scores[best_class]

    if best_score < MIN_CONFIDENCE:
        return "unknown", round(best_score, 2)

    return best_class, round(best_score, 2)


def _score(value: float, low: float, high: float, min_conf: float, max_conf: float) -> float:
    """Lineare Interpolation von value im Bereich [low, high] → [min_conf, max_conf]."""
    if high == low:
        return min_conf
    t = max(0.0, min(1.0, (value - low) / (high - low)))
    return round(min_conf + t * (max_conf - min_conf), 3)
