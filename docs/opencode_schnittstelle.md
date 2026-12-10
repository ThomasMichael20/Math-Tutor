# OpenCode-Schnittstelle — Entscheidung und Belege

**Stand:** 09.12.2026
**Getestete Version:** `opencode v2.3.2` (Windows 11, PowerShell)

## 1. Geprüfte Wege

| Weg | Befehl | Ergebnis |
|---|---|---|
| Einmal-Aufruf CLI | `opencode run --auto --format json "Antworte nur mit: OK"` | Funktioniert. JSON-Event-Stream, Text-Event enthält `"text":"OK"`. |
| Lokaler Server + HTTP-API | `opencode serve --port 4097 --stdio` | Startet, meldet `{"url":"http://127.0.0.1:4097"}`. Endpunkte aus OpenAPI-Doku: `POST /api/session`, `POST /api/session/{id}/prompt`, `GET /api/event` (SSE). |
| SDK (JS) | `@opencode/sdk` (npm/bun) | Doku belegt, aber JS-Runtime nötig — für Python-App ungeeignet. |

## 2. Lokal verifizierte Befehle

- `opencode --version` → `opencode v2.3.2`
- `opencode run --help` → Flags: `--auto`, `--format json`, `--model`, `--session`, `--continue`
- `opencode serve --help` → Flags: `--port`, `--hostname`, `--stdio`, `--cors`
- Kurzprobe: `opencode run --auto --format json "Antworte nur mit: OK"` lieferte Event `{"type":"text", ... "text":"OK"}`.

## 3. Entscheidung

**Weg B: `opencode run` als Unterprozess.**

Begründung:
- Der Server-Modus (`opencode serve`) ist belegt, aber die HTTP-API ist als „experimental" markiert und das Session-/Prompt-/Event-Polling über SSE aus Python heraus deutlich fehleranfälliger als ein einzelner CLI-Aufruf mit JSON-Stream.
- `opencode run --auto --format json` liefert einen maschinenlesbaren Stream und beendet sich selbst — kein Zombie-Prozess möglich, da der Unterprozess bei App-Ende gekillt wird.
- `--auto` unterdrückt interaktive Permission-Abfragen (Pflicht für unbeaufsichtigten Betrieb).
- Für den Chat-Verlauf: `opencode run --session <id> --continue` erlaubt sitzungsbasiertes Fortsetzen.

## 4. Quellen

- https://opencode.ai/docs/cli/ (Abschnitt „Automation": `opencode run`)
- https://opencode.ai/docs/build/api (OpenAPI 3.1.0, 209 Operationen; Session-Routen `POST /api/session/{sessionID}/prompt`, Event-Stream `GET /api/event`)
- https://opencode.ai/docs/build/sdk/ (JS-SDK, in Python nicht nutzbar)
- Lokal: `opencode --help`, `opencode run --help`, `opencode serve --help`, `opencode --version`
