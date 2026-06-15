"""
LärmWächter — PC-Simulator
Simuliert einen Sensor-Node ohne Hardware.
Sendet Messwerte und zufällige Events an die API.

Starten:
    python sensors/simulator.py
    python sensors/simulator.py --events 5 --interval 3
"""

import argparse
import random
import time
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Optional
import urllib.request
import urllib.error
import json

API_BASE  = "http://localhost:8000"
NODE_ID   = "node-biel-sim-001"
NODE_NAME = "Simulator Biel-Zentrum"
LAT       = 47.1368
LON       = 7.2468

CLASSES = [
    ("auto",            0.30),
    ("poser_engine_rev",0.10),
    ("bus",             0.15),
    ("garbage_truck",   0.08),
    ("street_cleaner",  0.05),
    ("humans",          0.12),
    ("music_event",     0.05),
    ("construction",    0.07),
    ("birds",           0.05),
    ("unknown",         0.03),
]


def _post(path: str, data: dict) -> Optional[dict]:
    url = f"{API_BASE}{path}"
    body = json.dumps(data).encode()
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code}: {e.read().decode()}")
    except Exception as e:
        print(f"  Fehler: {e}")
    return None


def register():
    print(f"[SIM] Registriere Node {NODE_ID}...")
    result = _post("/nodes/register", {
        "node_id": NODE_ID,
        "name": NODE_NAME,
        "lat": LAT,
        "lon": LON,
        "location_label": "Biel Simulation",
    })
    if result:
        print(f"[SIM] Node: {result}")


def random_db() -> tuple[float, float, float]:
    base = random.gauss(58, 8)
    base = max(35.0, min(95.0, base))
    peak = base + random.uniform(5, 18)
    rms  = 10 ** ((base - 94) / 20)
    return round(base, 1), round(peak, 1), round(rms, 4)


def random_air() -> dict:
    return {
        "pm25":        round(random.uniform(3, 20), 1),
        "pm10":        round(random.uniform(5, 35), 1),
        "co2":         round(random.uniform(420, 900)),
        "voc_index":   round(random.uniform(50, 200)),
        "temperature": round(random.uniform(10, 35), 1),
        "humidity":    round(random.uniform(30, 80), 1),
    }


def weighted_choice(choices):
    r = random.random()
    total = 0.0
    for val, weight in choices:
        total += weight
        if r <= total:
            return val
    return choices[-1][0]


def send_measurement(with_air: bool = True):
    db_a, db_peak, rms = random_db()
    ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    payload = {
        "node_id":   NODE_ID,
        "timestamp": ts,
        "lat": LAT + random.uniform(-0.0005, 0.0005),
        "lon": LON + random.uniform(-0.0005, 0.0005),
        "db_a":   db_a,
        "db_peak": db_peak,
        "rms":    rms,
    }
    if with_air:
        payload.update(random_air())
    result = _post("/measurements", payload)
    if result:
        print(f"[SIM] Messwert: {db_a} dB(A)  id={result.get('id')}")
    return db_a


def send_event(db_a: float):
    duration_ms = random.randint(800, 12000)
    db_max = db_a + random.uniform(3, 15)
    db_avg = db_a + random.uniform(0, 5)
    cls    = weighted_choice(CLASSES)
    conf   = round(random.uniform(0.45, 0.97), 2)

    now = datetime.now(timezone.utc)
    start = now.isoformat().replace("+00:00", "Z")
    end   = now.isoformat().replace("+00:00", "Z")

    payload = {
        "node_id":         NODE_ID,
        "start_time":      start,
        "end_time":        end,
        "lat": LAT + random.uniform(-0.001, 0.001),
        "lon": LON + random.uniform(-0.001, 0.001),
        "duration_ms":     duration_ms,
        "db_max":          round(db_max, 1),
        "db_avg":          round(db_avg, 1),
        "predicted_class": cls,
        "confidence":      conf,
    }
    result = _post("/events", payload)
    if result:
        print(f"[SIM] Event: {cls} {duration_ms}ms {db_max:.1f}dB  id={result.get('id')}")


def main():
    parser = argparse.ArgumentParser(description="LärmWächter Sensor-Simulator")
    parser.add_argument("--interval", type=float, default=5.0,
                        help="Sekunden zwischen Messungen (default: 5)")
    parser.add_argument("--events", type=int, default=0,
                        help="Anzahl sofort generierter Test-Events (default: 0)")
    parser.add_argument("--no-air", action="store_true",
                        help="Keine Luftdaten senden")
    parser.add_argument("--count", type=int, default=0,
                        help="Nur N Messungen senden, dann stoppen (0 = endlos)")
    args = parser.parse_args()

    register()

    # Sofort Test-Events generieren
    if args.events > 0:
        print(f"\n[SIM] Generiere {args.events} Test-Events...")
        for _ in range(args.events):
            db_a, _, _ = random_db()
            send_event(db_a + random.uniform(5, 20))
        print()

    print(f"[SIM] Sende Messwerte alle {args.interval}s (Ctrl+C zum Stoppen)\n")
    sent = 0
    try:
        while True:
            db_a = send_measurement(with_air=not args.no_air)

            # ~20% Chance auf Event bei hohem Pegel
            if db_a > 62 and random.random() < 0.2:
                send_event(db_a)

            sent += 1
            if args.count and sent >= args.count:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[SIM] Gestoppt.")


if __name__ == "__main__":
    main()
