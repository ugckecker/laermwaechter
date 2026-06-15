# ARCHITECTURE.md

# LärmWächter / Urban Noise Mapper — Architektur

## 1. Ziel

LärmWächter ist ein System zur Erfassung, Analyse und Visualisierung von urbanem Verkehrs- und Umgebungslärm.

Kernziel:

- Sensor-Nodes messen Schallpegel und optional Luftdaten.
- Events werden erkannt, gespeichert und klassifiziert.
- Eine interaktive Karte zeigt Live-Lärm, historische Events und Hotspots.
- KI-Modelle klassifizieren Geräuschquellen.

## 2. Leitprinzipien

1. Erst stabiler Datenfluss, dann KI.
2. Erst SQLite, später PostgreSQL/PostGIS.
3. Keine dauerhafte Audioüberwachung ohne klare Datenschutzlogik.
4. Sensor-Nodes senden primär Messwerte und Features, nicht permanent Roh-Audio.
5. Jeder Entwicklungsschritt muss testbar bleiben.
6. Keine unnötige Komplexität in Phase 1.
7. Alles Wissen wird in Markdown dokumentiert.
8. Jede Entscheidung wird nachvollziehbar beschriftet.
9. Agenten dürfen nur in klar abgegrenzten Aufgaben arbeiten.
10. Schweizer Clockwork: klein, präzise, reproduzierbar.

## 3. Zielarchitektur

```text
[SENSOR NODE]
ESP32 / Raspberry Pi
- Mikrofon
- optional Luftsensoren
- Event-Erkennung lokal oder serverseitig

        ↓ HTTP/MQTT

[INGEST API]
FastAPI
- /health
- /nodes
- /measurements
- /events

        ↓

[DATABASE]
SQLite zuerst
später PostgreSQL + PostGIS

        ↓

[CLASSIFICATION SERVICE]
Python
- Regeln zuerst
- später ML

        ↓

[MAP FRONTEND]
Leaflet / MapLibre
- Marker
- Heatmap
- Filter
- Eventdetails

        ↓

[KNOWLEDGE SYSTEM]
Markdown Vault
- Architektur
- Tasks
- Entscheidungen
- Sensorprotokolle
- Fehlerberichte
- Labels
```

## 4. Komponenten

## 4.1 Sensor Node

Mögliche Hardware:

- ESP32 für einfache Messwerte
- Raspberry Pi für Audio-Feature-Extraktion und lokale KI
- Mikrofonmodul
- optional GPS oder feste Standortkonfiguration
- Luftsensoren:
  - SPS30 für PM1/PM2.5/PM10
  - SCD41 für CO2
  - SGP40/BME680 für VOC
  - BME280 für Temperatur/Luftfeuchte/Druck

Aufgaben:

- Node-ID verwalten
- Zeitstempel setzen
- Schallpegel messen
- Event-Kandidaten erkennen
- Luftdaten lesen
- Daten an API senden

Empfohlenes Measurement-Format:

```json
{
  "node_id": "node-biel-001",
  "timestamp": "2026-05-18T12:00:00Z",
  "lat": 47.1368,
  "lon": 7.2468,
  "noise": {
    "db_a": 63.4,
    "db_peak": 81.2,
    "rms": 0.32
  },
  "air": {
    "pm25": 6.2,
    "pm10": 10.1,
    "co2": 520,
    "voc_index": 110,
    "temperature": 21.4,
    "humidity": 45.0
  }
}
```

## 4.2 Event-Erkennung

Ein Event ist ein zeitlich begrenztes Geräusch mit relevanter Intensität oder Signatur.

Beispiele:

- lautes Aufheulen
- vorbeifahrender Bus
- Müllauto
- Baustellenlärm
- Menschenmenge
- Musik/Fest
- Vogelgesang

Minimaler Event-Datensatz:

```json
{
  "node_id": "node-biel-001",
  "start_time": "2026-05-18T12:00:01Z",
  "end_time": "2026-05-18T12:00:07Z",
  "duration_ms": 6000,
  "db_max": 86.5,
  "db_avg": 72.1,
  "features": {
    "spectral_centroid": 2400,
    "zero_crossing_rate": 0.12,
    "low_band_energy": 0.44,
    "mid_band_energy": 0.33,
    "high_band_energy": 0.23
  },
  "predicted_class": "poser_engine_rev",
  "confidence": 0.71
}
```

## 4.3 Backend / API

Empfohlener Stack:

- Python
- FastAPI
- Pydantic/SQLModel
- SQLite
- Uvicorn

FastAPI unterstützt modulare Router für grössere Anwendungen; das passt zum Aufbau in getrennte Bereiche wie nodes, measurements und events.

Empfohlene Struktur:

```text
backend/
  app/
    main.py
    core/
      config.py
    db/
      database.py
      models.py
    api/
      routes_nodes.py
      routes_measurements.py
      routes_events.py
      routes_health.py
    services/
      classifier.py
      event_detection.py
      geo.py
    schemas/
      node.py
      measurement.py
      event.py
  tests/
```

## 4.4 Datenbank

Phase 1: SQLite.

Warum:

- lokal einfach
- keine Serveradministration
- stabil genug für Prototyp
- ideal für Embedded-/IoT-nahe Systeme
- später migrierbar

Später:

- PostgreSQL
- PostGIS für räumliche Abfragen
- TimescaleDB optional für Zeitreihen

Tabellen:

### nodes

```text
id
node_id
name
lat
lon
location_label
created_at
last_seen_at
status
```

### measurements

```text
id
node_id
timestamp
lat
lon
db_a
db_peak
rms
pm25
pm10
co2
voc_index
temperature
humidity
```

### events

```text
id
node_id
start_time
end_time
lat
lon
duration_ms
db_max
db_avg
predicted_class
confidence
features_json
audio_clip_path_optional
review_status
human_label_optional
```

### labels

```text
id
event_id
label
created_at
source
notes
```

## 4.5 Frontend / Karte

Start:

- Leaflet
- OpenStreetMap Tiles
- einfache HTML/JS-App oder Vite später

Leaflet ist eine etablierte Open-Source-Bibliothek für interaktive Karten und unterstützt GeoJSON, Marker und Popups.

Phase-1-Funktionen:

- Karte zentriert auf Biel/Bienne
- Marker für Sensor-Nodes
- CircleMarker für Events
- Farbe nach Lautstärke
- Popup mit Eventdetails
- Filter nach Klasse
- Zeitbereich: letzte Stunde, 24h, 7 Tage

Später:

- MapLibre
- Heatmap Layer
- Clustering
- Zeitverlauf
- Admin-Panel

## 4.6 KI-Klassifikation

Phase 1: Regeln.

Beispiele:

- hoher Pegel + kurzer Anstieg + tiefe/mittlere Energie → möglicher Motor/Poser
- lange Dauer + mittlere tiefe Energie → Bus/Müllauto
- breitbandiges, wiederholtes Hämmern → Baustelle
- hohe Frequenz, kurze Muster, niedriger Pegel → Vögel

Phase 2:

- Pretrained Audio Embeddings
- manuell gelabelte Events
- Klassifikator trainieren

Phase 3:

- Edge-Klassifikation
- Active Learning
- Unsichere Events zur manuellen Prüfung

## 4.7 Datenschutz

Default-Regel:

```text
Audio wird lokal nur temporär verarbeitet.
Gespeichert werden primär Messwerte, Features, Klassen und Zeitpunkte.
Roh-Audio nur im Debug-/Training-Modus und manuell aktivierbar.
```

## 5. Datenfluss

```text
1. Sensor misst Pegel.
2. Eventlogik erkennt Kandidat.
3. Sensor sendet Measurement/Event an API.
4. API validiert.
5. API schreibt in DB.
6. Classifier ergänzt Klasse/Confidence.
7. Frontend ruft Daten ab.
8. Karte visualisiert.
9. Nutzer korrigiert Label.
10. Labels fliessen später ins Training.
```

## 6. API-Vorschlag

### GET /health

Prüft Serverstatus.

### POST /nodes/register

Registriert Sensor-Node.

### POST /measurements

Speichert Messwert.

### GET /measurements/recent

Gibt aktuelle Messwerte zurück.

### POST /events

Speichert Event.

### GET /events

Filter:

- from
- to
- node_id
- class
- min_db
- bbox

### PATCH /events/{id}/label

Manuelle Korrektur.

## 7. Risiken

1. Falsches Verzeichnis / Projektchaos.
2. Zu früh KI.
3. Datenschutzprobleme durch Audio.
4. Unkalibrierte Mikrofone.
5. ESP32 ist für Audio-KI limitiert.
6. Zu viele Sensorarten gleichzeitig.
7. Keine Testdaten.
8. Keine manuelle Label-Möglichkeit.
9. Kein klares Datenmodell.
10. Zu viel Automatisierung vor stabiler Architektur.

## 8. Beschlüsse

- FastAPI als Backend.
- SQLite zuerst.
- Leaflet zuerst.
- Sensor-Events statt Dauer-Audiostream.
- Regelbasierte Klassifikation zuerst.
- KI nach Datensammlung.
- Luftsensoren nach stabilem Noise-MVP.
- Markdown als zentrale Wissensschicht.
