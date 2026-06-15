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

## Claude-Code-Workflow (TASK-0702)

Jeder Task folgt immer dieser Reihenfolge — keine Abkürzungen:

### Schritt 1 — Lesen

Bevor etwas geändert wird:

- relevante Dateien lesen
- bestehende Tests verstehen
- Abhängigkeiten prüfen

### Schritt 2 — Plan zeigen

Vor jeder Codeänderung:

- welche Dateien werden geändert?
- was genau wird geändert?
- warum?
- gibt es Risiken?

Nutzer muss den Plan bestätigen (Gelb-Zone).

### Schritt 3 — Diff

- kleinste mögliche Änderung
- eine Sache auf einmal
- kein Refactoring nebenbei

### Schritt 4 — Testen

```powershell
# Backend
cd backend
pytest

# Smoke-Test
curl http://localhost:8000/health
```

Kein Commit ohne erfolgreichen Test.

### Schritt 5 — Dokumentation

Nach jeder Änderung aktualisieren:

- `TASKS.md` — Task abhaken
- `ARCHITECTURE.md` — falls Struktur geändert
- Inline-Kommentar falls nicht-offensichtlich

### Schritt 6 — Commit

```bash
git add <geänderte Dateien>
git commit -m "Phase N: kurze Beschreibung"
```

---

## Markdown-Rechte (TASK-0703)

### Agent darf ohne Rückfrage (Grün)

- `TASKS.md` — Tasks abhaken (`[ ]` → `[x]` oder `✅`)
- `TASKS.md` — Implementierungsnotizen unter fertigen Tasks ergänzen
- `README.md` — Status-Badges, Versions-Infos aktualisieren
- `ARCHITECTURE.md` — bestehende Sektionen ergänzen/präzisieren
- `docs/` — neue Dokumentationsdateien erstellen
- `AGENTS.md` — Notizen und Erkenntnisse anfügen

### Agent braucht Freigabe (Gelb)

- `ARCHITECTURE.md` — Architekturentscheidungen ändern
- `OPERATIONS.md` — Routinen ändern
- `AGENTS.md` — Sicherheitszonen ändern
- `ROADMAP.md` — Prioritäten oder Phasen ändern

### Agent darf nicht (Rot)

- `.env` oder beliebige Secrets-Dateien lesen/schreiben
- `TASKS.md` — Tasks löschen (nur abhaken)
- Dateien umbenennen oder verschieben ohne Plan
- Commits mit `--force` oder `--no-verify`

---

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
