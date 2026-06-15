# TASKS.md

# LärmWächter — Taskliste

## Arbeitsregel

Jeder Task ist klein, testbar und reversibel.

Keine grossen Umbauten.
Keine neuen Features ohne Test.
Keine KI, bevor API + DB + Karte stabil sind.

## Phase 0 — Projektordnung

### TASK-0001 — Projektordner prüfen

Ziel:
Sicherstellen, dass nicht im Windows-Systemordner gearbeitet wird.

Akzeptanzkriterien:

- Projekt liegt nicht unter `C:\Windows`.
- Projektordner heisst z. B. `laermwaechter`.
- README.md existiert.

Test:

```powershell
Get-Location
Get-ChildItem
```

oder:

```bash
pwd
ls
```

### TASK-0002 — Basisdateien anlegen

Dateien:

- README.md
- ARCHITECTURE.md
- ROADMAP.md
- TASKS.md
- KNOWLEDGE_SYSTEM.md
- AGENTS.md
- OPERATIONS.md

Akzeptanzkriterien:

- alle Dateien liegen im Projektroot
- keine Code-Dateien verändert

### TASK-0003 — Git initialisieren

```bash
git init
git add README.md ARCHITECTURE.md ROADMAP.md TASKS.md KNOWLEDGE_SYSTEM.md AGENTS.md OPERATIONS.md
git commit -m "Add project operating documents"
```

Akzeptanzkriterien:

- `git status` ist sauber

## Phase 1 — Backend MVP

### TASK-0101 — Backend-Ordnerstruktur erstellen

```text
backend/
  app/
    main.py
    api/
    core/
    db/
    schemas/
    services/
  tests/
```

Akzeptanzkriterien:

- Ordner existieren
- keine Businesslogik implementiert

### TASK-0102 — Python Environment erstellen

```bash
python -m venv .venv
```

Aktivieren:

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

WSL/Linux:

```bash
source .venv/bin/activate
```

Akzeptanzkriterien:

- `python --version` funktioniert
- virtuelle Umgebung aktiv

### TASK-0103 — Minimal-Abhängigkeiten installieren

```bash
pip install fastapi uvicorn sqlmodel pytest
pip freeze > requirements.txt
```

Akzeptanzkriterien:

- requirements.txt existiert
- keine unnötigen Pakete

### TASK-0104 — Health Endpoint bauen

Datei:

```text
backend/app/main.py
```

Endpoint:

```text
GET /health
```

Antwort:

```json
{"status":"ok"}
```

Test:

```bash
uvicorn app.main:app --reload
curl http://localhost:8000/health
```

### TASK-0105 — SQLite-Verbindung einrichten

Dateien:

```text
backend/app/db/database.py
backend/app/db/models.py
```

Akzeptanzkriterien:

- SQLite-Datei wird erzeugt
- DB-Verbindung funktioniert
- keine Tabellen ausser geplanten Basismodellen

### TASK-0106 — Node-Modell erstellen

Felder:

- id
- node_id
- name
- lat
- lon
- location_label
- created_at
- last_seen_at
- status

Akzeptanzkriterien:

- Tabelle wird erzeugt
- Test-Node kann gespeichert werden

### TASK-0107 — Measurement-Modell erstellen

Felder:

- node_id
- timestamp
- lat
- lon
- db_a
- db_peak
- rms
- pm25
- pm10
- co2
- voc_index
- temperature
- humidity

Akzeptanzkriterien:

- Messwert kann gespeichert werden
- fehlende Luftdaten sind erlaubt

### TASK-0108 — Event-Modell erstellen

Felder:

- node_id
- start_time
- end_time
- lat
- lon
- duration_ms
- db_max
- db_avg
- predicted_class
- confidence
- features_json
- review_status
- human_label_optional

Akzeptanzkriterien:

- Event kann gespeichert werden
- Event kann abgefragt werden

## Phase 2 — API

### TASK-0201 — POST /nodes/register

Akzeptanzkriterien:

- neuer Node wird gespeichert
- existierender Node wird aktualisiert
- ungültige Koordinaten werden abgelehnt

### TASK-0202 — POST /measurements

Akzeptanzkriterien:

- Messwert wird gespeichert
- unbekannter Node wird abgelehnt oder automatisch registriert, je nach Beschluss
- Timestamp wird validiert

### TASK-0203 — GET /measurements/recent

Akzeptanzkriterien:

- letzte Messwerte werden geliefert
- Limit-Parameter funktioniert

### TASK-0204 — POST /events

Akzeptanzkriterien:

- Event wird gespeichert
- Klasse darf `unknown` sein
- Confidence liegt zwischen 0 und 1

### TASK-0205 — GET /events

Filter:

- from
- to
- node_id
- class
- min_db

Akzeptanzkriterien:

- Filter funktionieren
- leere Resultate liefern `[]`

### TASK-0206 — PATCH /events/{id}/label

Akzeptanzkriterien:

- menschliches Label wird gespeichert
- review_status wird aktualisiert

## Phase 3 — Karte

### TASK-0301 — Frontend-Ordner erstellen

```text
frontend/
  index.html
  src/
    main.js
    api.js
    map.js
    styles.css
```

### TASK-0302 — Leaflet-Karte anzeigen

Akzeptanzkriterien:

- Karte lädt
- Zentrum Biel/Bienne
- Zoom sinnvoll

### TASK-0303 — Dummy-Events anzeigen

Akzeptanzkriterien:

- Marker sichtbar
- Popup zeigt Klasse, dB, Zeit

### TASK-0304 — API-Events anzeigen

Akzeptanzkriterien:

- Frontend ruft `/events`
- Marker aus echten API-Daten

### TASK-0305 — Filter einbauen

Filter:

- Klasse
- Zeitraum
- min dB

Akzeptanzkriterien:

- Filter verändert sichtbare Marker

## Phase 4 — Sensoren

### TASK-0401 — Sensor-Datenvertrag definieren

Datei:

```text
docs/SENSOR_PROTOCOL.md
```

Inhalt:

- JSON Format
- Pflichtfelder
- optionale Felder
- Fehlercodes

### TASK-0402 — ESP32 Minimal-Sender

Akzeptanzkriterien:

- sendet Dummy-dB-Werte
- Server speichert Daten

### TASK-0403 — Mikrofon-Messung integrieren

Akzeptanzkriterien:

- RMS wird gelesen
- einfache dB-Schätzung vorhanden
- Kalibrierung als TODO markiert

### TASK-0404 — Luftsensor BME280 integrieren

Akzeptanzkriterien:

- Temperatur
- Feuchtigkeit
- Druck optional

### TASK-0405 — Luftsensor SPS30/SCD41 integrieren

Akzeptanzkriterien:

- PM2.5
- PM10
- CO2

## Phase 5 — Event-Erkennung ✅

### TASK-0501 — Schwellenwertlogik ✅

Implementiert in `backend/app/services/event_detection.py`:
- `EventDetector` Klasse mit State Machine pro Node
- Schwelle: 65 dB(A), Mindestdauer: 500ms, Ruhezeit: 2000ms

### TASK-0502 — Feature-Extraktion ✅

Implementiert in `extract_features()` in `event_detection.py`:
- db_max, db_avg, impulsiveness (db_max - db_avg)
- duration_ms, duration_s
- hour, daytime (morning/day/evening/night)
- Note: ZCR/Spectral Centroid erfordern Roh-Audio (für Phase 6 KI-Modell vorgesehen)

### TASK-0503 — Regelbasierter Classifier ✅

Implementiert in `backend/app/services/classifier.py`:
- Alle 10 Klassen: auto, poser_engine_rev, bus, garbage_truck, street_cleaner,
  humans, music_event, construction, birds, unknown
- 10/10 Tests bestanden
- Automatisch bei POST /events aufgerufen wenn predicted_class="unknown"

## Phase 6 — KI ✅

### TASK-0601 — Label-Workflow ✅

- `LabelHistory` Tabelle in models.py
- PATCH /events/{id}/label schreibt History-Eintrag bei jeder Änderung
- GET /events/{id}/history liefert komplette Label-Historie

### TASK-0602 — Dataset-Export ✅

Endpunkte in `backend/app/api/routes_export.py`:
- GET /export/events.csv — alle Events mit Metadaten
- GET /export/features.csv — extrahierte Features (aus features_json)
- GET /export/labels.csv — nur manuell gelabelte Events (Trainingsdaten)

### TASK-0603 — Basismodell evaluieren ✅

- `ml/train_model.py` — RandomForest, Kreuzvalidierung, Feature-Importance, speichert ml/model.pkl
- `backend/app/services/ml_classifier.py` — lädt model.pkl, Fallback auf Regel-Classifier
- `classify_best(features)` → (class, confidence, source="ml"|"rules")
- Unsichere Events (confidence < 0.45) → unknown
- scikit-learn zu requirements.txt hinzugefügt

## Phase 7 — Agenten ✅

### TASK-0701 — Agenten-Regeln definieren ✅

`AGENTS.md` existiert mit Sicherheitszonen Grün/Gelb/Rot, Rollen für Claude Code und OpenClaw,
Agenten-Review-Checkliste und Standard-Prompt.

### TASK-0702 — Claude-Code-Workflow standardisieren ✅

In `AGENTS.md` dokumentiert:
- Schritt 1: Lesen → Schritt 2: Plan (Gelb-Zone, Freigabe nötig) → Schritt 3: Diff →
  Schritt 4: Test → Schritt 5: Dokumentation → Schritt 6: Commit

### TASK-0703 — Agent darf Markdown pflegen ✅

In `AGENTS.md` dokumentiert:
- Grün: TASKS.md abhaken, README/docs ergänzen, ARCHITECTURE.md präzisieren
- Gelb: Architekturentscheidungen, Routinen, Roadmap-Prioritäten ändern
- Rot: Secrets lesen, Tasks löschen, Force-Commits

## Phase 8 — Betrieb ✅

### TASK-0801 — Tagesroutine definieren ✅

In `OPERATIONS.md`: 6-Schritte-Tagesroutine (Zustand prüfen → Task wählen → Umsetzen →
Testen → Dokumentieren → Commit), inkl. 10 Clockwork-Regeln.

### TASK-0802 — Weekly Review ✅

In `OPERATIONS.md`: offene Tasks, ARCHITECTURE.md, ROADMAP.md, technische Schulden,
Sensorstatus, Datenqualität, Labels prüfen.

### TASK-0803 — Monatsreview ✅

In `OPERATIONS.md`: Was funktioniert real, Sensor-Qualität, schwierige Klassen,
Automatisierung vs. Chaos, Agenten-Nutzen.
