# ROADMAP.md

# LärmWächter — Roadmap

## Phase 0 — Ordnung

Ziel:
Projekt aus Chaos in kontrollierte Struktur bringen.

Ergebnis:

- Projektroot korrekt
- Markdown-Wissensbasis vorhanden
- Git aktiv
- Tasks dokumentiert

## Phase 1 — Backend MVP

Ziel:
FastAPI kann Messwerte und Events speichern.

Ergebnis:

- /health
- /nodes/register
- /measurements
- /events
- SQLite DB

## Phase 2 — Karte MVP

Ziel:
Events werden auf einer Karte angezeigt.

Ergebnis:

- Leaflet Karte
- Event-Marker
- Popups
- Filter

## Phase 3 — Sensor MVP

Ziel:
Ein Sensor sendet echte oder simulierte Messwerte.

Ergebnis:

- Node sendet Daten
- Server speichert
- Karte zeigt Daten

## Phase 4 — Event-Erkennung

Ziel:
Lärm wird nicht nur gemessen, sondern in Events segmentiert.

Ergebnis:

- Start/Stop Eventlogik
- Features
- regelbasierte Klasse

## Phase 5 — Luftsensorik

Ziel:
Lärm und Luftdaten werden gemeinsam analysiert.

Ergebnis:

- PM2.5
- PM10
- CO2
- VOC
- Temperatur
- Feuchtigkeit

## Phase 6 — KI

Ziel:
Klassifikation wird datengetrieben.

Ergebnis:

- Labelsystem
- Dataset Export
- Modelltest
- Confidence
- Unknown Handling

## Phase 7 — Deployment

Ziel:
System läuft stabil ausserhalb des Entwicklaptops.

Ergebnis:

- Server Deployment
- Sensor Deployment
- Backups
- Monitoring

## Phase 8 — Schweizer Clockwork

Ziel:
System wird nicht nur gebaut, sondern geführt.

Ergebnis:

- tägliche Routine
- Weekly Review
- Monatsreview
- Agentenpflege
- technische Schulden sichtbar
- Wissen vollständig in Markdown
