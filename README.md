# LärmWächter / Urban Noise Mapper

Ein Schweizer- für urbane Lärm- und Luftdaten.

## Mission

LärmWächter macht urbanen Lärm sichtbar, messbar und verständlich.

Das System sammelt Messwerte von Sensor-Nodes, erkennt Lärmereignisse, klassifiziert Geräuschquellen mit KI und visualisiert alles auf einer interaktiven Karte.

## Kernfeatures

- Live-Lärmkarte
- Sensor-Nodes
- Event-Erkennung
- KI-Klassifikation
- Luftsensorik
- Markdown-Wissenssystem
- Agenten-gestützte Pflege
- Schweizer-Clockwork-Betriebssystem

## Geräuschklassen

- Auto normal
- Poser-Aufheulen / provozierender Lärm
- Bus
- Müllauto
- Strassenwaschauto
- Menschen
- Fest / Strassenmusik
- Baustelle
- Vögel
- unbekannt

## Tech Stack

- Backend: FastAPI
- Datenbank: SQLite zuerst, später PostgreSQL/PostGIS
- Karte: Leaflet zuerst, später MapLibre
- Sensoren: ESP32 / Raspberry Pi
- KI: regelbasiert zuerst, später YAMNet/PANNs/custom classifier
- Dokumentation: Markdown
- Agenten: Claude Code / lokale Agenten / später Orchestrierung

## Betriebsprinzip

Erst Ordnung.
Dann Datenfluss.
Dann Karte.
Dann Sensoren.
Dann KI.
Dann Automatisierung.
Dann Skalierung.
