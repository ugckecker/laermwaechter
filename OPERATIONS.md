# OPERATIONS.md

# Schweizer Clockwork — Betriebsmodell

## Zweck

Das Projekt wird wie ein präzises Uhrwerk geführt.

Nicht hektisch.
Nicht chaotisch.
Nicht tool-getrieben.

Sondern:

- klar
- klein
- überprüfbar
- dokumentiert
- wiederholbar

## Tagesroutine

Dauer: 20 Minuten Minimum.

### 1. Zustand prüfen

```bash
git status
```

Fragen:

- Wo bin ich?
- Welche Dateien sind geändert?
- Gibt es Chaos?
- Bin ich im richtigen Projektordner?

### 2. Einen Task wählen

Nur ein Task gleichzeitig.

Kriterium:

- klein
- testbar
- wertvoll

### 3. Umsetzen

Regel:

```text
Eine Änderung.
Ein Test.
Eine Dokumentation.
Ein Commit.
```

### 4. Testen

Je nach Bereich:

```bash
pytest
curl http://localhost:8000/health
```

Frontend:

- Karte lädt
- Marker sichtbar
- Console ohne kritische Fehler

### 5. Dokumentieren

Aktualisieren:

- TASKS.md
- Decision Record
- Error Log falls Fehler
- Sensor Log falls Hardware

### 6. Commit

```bash
git add .
git commit -m "Describe small completed task"
```

## Weekly Review

Einmal pro Woche:

- offene Tasks prüfen
- ARCHITECTURE.md aktualisieren
- ROADMAP.md aktualisieren
- technische Schulden markieren
- Sensorstatus prüfen
- Datenqualität prüfen
- Labels prüfen

## Monatsreview

Einmal pro Monat:

- Was funktioniert real?
- Was ist nur Fantasie?
- Welche Sensoren liefern Mist?
- Welche Klassen sind schwer?
- Welche Automatisierung spart wirklich Zeit?
- Welche Agenten verursachen Chaos?

## Clockwork-Regeln

1. Kein Task ohne Akzeptanzkriterium.
2. Kein Code ohne Test.
3. Keine KI ohne Daten.
4. Keine Sensorik ohne Kalibrierungsnotiz.
5. Keine Automatisierung ohne Log.
6. Keine Entscheidung ohne Markdown.
7. Kein grosses Refactoring ohne Plan.
8. Kein Arbeiten in Systemordnern.
9. Kein Vertrauen ohne `git status`.
10. Jede Woche muss das System verständlicher sein als vorher.
