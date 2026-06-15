# Sensor-Protokoll

## Übersicht

Sensor-Nodes senden Messwerte und Events per HTTP POST an die LärmWächter API.
Kein dauerhafter Audiostream. Nur Messwerte, Features und Klassen.

## Endpoint

```
POST http://<server>:8000/measurements
POST http://<server>:8000/events
POST http://<server>:8000/nodes/register
```

## Node-Registrierung

Beim Start einmalig:

```json
POST /nodes/register
{
  "node_id": "node-biel-001",
  "name": "Bahnhofstrasse Nord",
  "lat": 47.1368,
  "lon": 7.2468,
  "location_label": "Biel Bahnhof"
}
```

## Messwert-Format

```json
POST /measurements
{
  "node_id": "node-biel-001",
  "timestamp": "2026-06-15T12:00:00Z",
  "lat": 47.1368,
  "lon": 7.2468,
  "db_a": 63.4,
  "db_peak": 81.2,
  "rms": 0.32,
  "pm25": 6.2,
  "pm10": 10.1,
  "co2": 520,
  "voc_index": 110,
  "temperature": 21.4,
  "humidity": 45.0
}
```

### Pflichtfelder

| Feld        | Typ    | Beschreibung              |
|-------------|--------|---------------------------|
| node_id     | string | Eindeutige Node-ID        |
| timestamp   | ISO8601| UTC-Zeitstempel           |
| lat         | float  | Breitengrad               |
| lon         | float  | Längengrad                |

### Optionale Felder

| Feld        | Einheit | Sensor         |
|-------------|---------|----------------|
| db_a        | dB(A)   | Mikrofon       |
| db_peak     | dB      | Mikrofon       |
| rms         | 0–1     | Mikrofon       |
| pm25        | µg/m³   | SPS30          |
| pm10        | µg/m³   | SPS30          |
| co2         | ppm     | SCD41          |
| voc_index   | 0–500   | SGP40          |
| temperature | °C      | BME280         |
| humidity    | %rH     | BME280         |

## Event-Format

```json
POST /events
{
  "node_id": "node-biel-001",
  "start_time": "2026-06-15T12:00:01Z",
  "end_time": "2026-06-15T12:00:07Z",
  "lat": 47.1368,
  "lon": 7.2468,
  "duration_ms": 6000,
  "db_max": 86.5,
  "db_avg": 72.1,
  "predicted_class": "poser_engine_rev",
  "confidence": 0.71,
  "features_json": "{\"spectral_centroid\": 2400, \"zcr\": 0.12}"
}
```

### Gültige Klassen

- auto
- poser_engine_rev
- bus
- garbage_truck
- street_cleaner
- humans
- music_event
- construction
- birds
- unknown

## Sendeintervall

| Modus       | Intervall |
|-------------|-----------|
| Messwerte   | 10s       |
| Events      | sofort nach Erkennung |
| Registrierung | beim Start, danach alle 5min |

## Fehlercodes

| HTTP | Bedeutung                      |
|------|-------------------------------|
| 201  | Erfolgreich gespeichert        |
| 404  | Node nicht registriert         |
| 422  | Validierungsfehler (Format)    |
| 500  | Serverfehler                   |

## Datenschutz

- Kein Roh-Audio wird gesendet.
- Nur Messwerte, Features und Klassen.
- Roh-Audio nur lokal im Debug-Modus.
