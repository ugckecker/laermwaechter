"""
LärmWächter — Server-seitiger Event-Detektor
Verarbeitet einen Stream von Messwerten (db_a, timestamp) pro Node
und gibt abgeschlossene Events zurück.

Wird verwendet, wenn Sensoren nur Rohmesswerte senden
(keine eingebaute Event-Erkennung wie beim ESP32).
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone


THRESHOLD_DB      = 65.0   # dB(A) Schwelle für Event-Beginn
MIN_DURATION_MS   = 500    # Mindestdauer damit Event gültig ist
QUIET_TIME_MS     = 2000   # Ruhezeit nach letztem Ausschlag bis Event endet


@dataclass
class _NodeState:
    active: bool = False
    start_time: datetime | None = None
    quiet_since: datetime | None = None
    db_values: list[float] = field(default_factory=list)


def extract_features(
    db_max: float,
    db_avg: float,
    duration_ms: int,
    start_time: datetime | None = None,
) -> dict:
    """Berechnet klassifikations-relevante Features aus Event-Kenngrößen."""
    hour = start_time.hour if start_time else 12

    impulsiveness = round(db_max - db_avg, 2)   # hoher Wert = kurzer Lärmpeak
    duration_s    = round(duration_ms / 1000, 2)

    # Tageszeit-Kategorie (für Garbage Truck, Street Cleaner, usw.)
    if 5 <= hour < 9:
        daytime = "morning"
    elif 9 <= hour < 18:
        daytime = "day"
    elif 18 <= hour < 22:
        daytime = "evening"
    else:
        daytime = "night"

    return {
        "db_max":        db_max,
        "db_avg":        db_avg,
        "impulsiveness": impulsiveness,
        "duration_ms":   duration_ms,
        "duration_s":    duration_s,
        "hour":          hour,
        "daytime":       daytime,
    }


class EventDetector:
    """
    Zustandsmaschine pro Node.
    Aufruf: detector.process(node_id, timestamp, db_a)
    Rückgabe: dict mit Event-Daten wenn Event abgeschlossen, sonst None.
    """

    def __init__(self):
        self._states: dict[str, _NodeState] = {}

    def process(
        self,
        node_id: str,
        timestamp: datetime,
        db_a: float,
        lat: float = 0.0,
        lon: float = 0.0,
    ) -> dict | None:
        state = self._states.setdefault(node_id, _NodeState())

        if db_a >= THRESHOLD_DB:
            if not state.active:
                state.active     = True
                state.start_time = timestamp
                state.db_values  = []
            state.db_values.append(db_a)
            state.quiet_since = timestamp
            return None

        if state.active and state.quiet_since is not None:
            quiet_ms = (timestamp - state.quiet_since).total_seconds() * 1000
            if quiet_ms >= QUIET_TIME_MS:
                event = self._finish_event(node_id, state, timestamp, lat, lon)
                state.active    = False
                state.db_values = []
                return event

        return None

    def _finish_event(
        self,
        node_id: str,
        state: _NodeState,
        now: datetime,
        lat: float,
        lon: float,
    ) -> dict | None:
        if not state.db_values or state.start_time is None:
            return None

        duration_ms = int((state.quiet_since - state.start_time).total_seconds() * 1000)
        if duration_ms < MIN_DURATION_MS:
            return None

        db_max = round(max(state.db_values), 1)
        db_avg = round(sum(state.db_values) / len(state.db_values), 1)

        features = extract_features(db_max, db_avg, duration_ms, state.start_time)

        return {
            "node_id":    node_id,
            "start_time": state.start_time.isoformat(),
            "end_time":   state.quiet_since.isoformat(),
            "lat":        lat,
            "lon":        lon,
            "duration_ms": duration_ms,
            "db_max":     db_max,
            "db_avg":     db_avg,
            "features":   features,
        }

    def reset(self, node_id: str):
        """Zustand eines Nodes zurücksetzen (z.B. bei Neuregistrierung)."""
        self._states.pop(node_id, None)
