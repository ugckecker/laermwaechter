# KNOWLEDGE_SYSTEM.md

# Markdown-Wissenssystem

## Zweck

Alles Wissen des Projekts wird in Markdown verwandelt.

Keine losen Notizen.
Keine unbeschrifteten Entscheidungen.
Keine unsichtbaren Annahmen.

## Grundstruktur

```text
docs/
  00_INDEX.md
  01_DECISIONS/
  02_SENSORS/
  03_API/
  04_DATABASE/
  05_FRONTEND/
  06_AI/
  07_OPERATIONS/
  08_FIELD_NOTES/
  09_ERRORS/
  10_LABELS/
```

## Dokumenttypen

## 1. Decision Record

Dateiname:

```text
YYYY-MM-DD-short-title.md
```

Template:

```markdown
# Entscheidung: Titel

## Datum

YYYY-MM-DD

## Kontext

Was war das Problem?

## Entscheidung

Was wurde entschieden?

## Alternativen

Welche Optionen gab es?

## Konsequenzen

Was wird einfacher?
Was wird schwieriger?

## Status

accepted / superseded / rejected
```

## 2. Sensor-Protokoll

```markdown
# Sensor: Name

## Hardware

## Pins

## Messwerte

## Kalibrierung

## Bekannte Probleme

## Testdatum

## Ergebnis
```

## 3. Fehlerbericht

```markdown
# Fehler: Titel

## Datum

## Symptom

## Ursache

## Lösung

## Prävention

## Verwandte Dateien
```

## 4. Label-Notiz

```markdown
# Label: Event-ID

## Datum

## Vermutete Klasse

## Menschliches Label

## Begründung

## Unsicherheit

## Audio vorhanden

ja/nein
```

## 5. Agenten-Log

```markdown
# Agent Run

## Datum

## Agent

## Aufgabe

## Änderungen

## Tests

## Ergebnis

## Nächste Schritte
```

## Regeln

- Jede technische Entscheidung bekommt einen Decision Record.
- Jeder Sensor bekommt ein eigenes Dokument.
- Jeder wiederkehrende Fehler wird dokumentiert.
- Jede Agenten-Änderung wird geloggt.
- Markdown ist die Wahrheitsschicht.
- Code ohne Dokumentation ist unfertig.
