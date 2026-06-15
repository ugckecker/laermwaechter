# AGENTS.md

# Agenten-Betriebssystem

## Zweck

Agenten sollen das Projekt schneller machen, nicht chaotischer.

## Erlaubte Agenten

## Claude Code

Rolle:

- Code lesen
- Architektur erklären
- kleine Tasks umsetzen
- Tests schreiben
- Dokumentation aktualisieren

Regeln:

1. Erst lesen.
2. Erst Plan.
3. Dann Diff.
4. Dann Test.
5. Dann Dokumentation.
6. Nie grosse Änderungen ohne Freigabe.

## OpenClaw / lokale Agenten

Rolle:

- Wissensorganisation
- Markdown-Pflege
- einfache Automatisierung
- nicht für Geheimnisse
- nicht für produktive Credentials

## Agenten-Sicherheitszonen

## Grün

Agent darf ohne Rückfrage:

- Markdown-Dateien erstellen
- README aktualisieren
- Tasks abhaken
- Tests vorschlagen
- Projektstruktur beschreiben

## Gelb

Agent braucht Freigabe:

- Code ändern
- Dependencies hinzufügen
- Datenbankschema ändern
- API-Kontrakte ändern

## Rot

Agent darf nicht ohne explizite Freigabe:

- Dateien löschen
- Secrets lesen
- Credentials speichern
- Datenbank löschen
- Systempfade verändern
- produktive Deployments ändern

## Standard-Prompt für Claude Code

```text
Du bist Lead Engineer für LärmWächter.

Arbeite nach Schweizer Clockwork:
- zuerst lesen
- dann planen
- dann kleine Änderung
- dann testen
- dann dokumentieren

Ändere nur Dateien, die für den aktuellen Task nötig sind.
Zeige vor Codeänderungen einen Plan.
Nach der Änderung:
- zeige Diff-Zusammenfassung
- nenne Tests
- aktualisiere TASKS.md falls passend
```

## Agenten-Review

Nach jedem Agentenlauf prüfen:

- Welche Dateien wurden geändert?
- Wurde getestet?
- Wurde dokumentiert?
- Ist die Änderung klein genug?
- Gibt es neue Risiken?
