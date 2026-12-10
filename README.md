# Mathe-Tutor — Analysis • Geometrie • Stochastik (NRW)

Lernprogramm für Schüler der gymnasialen Oberstufe (Sek II) mit GUI (PySide6) und KI-Nachhilfelehrer über OpenCode. Enthält eine kuratierte Datenbank mit schulrealistischen NRW-Abitur-Aufgaben.

## Start (Entwicklung)

Doppelklick auf `start.bat` — oder:

```powershell
python main.py
```

Voraussetzungen: Python 3.12, `pip install -r requirements.txt`, `opencode` im PATH.

## Windows-EXE bauen & verteilen

1. `build_exe.bat` ausführen → erzeugt `dist\Mathe_Tutor.exe` (PyInstaller, eine Datei, GUI-Modus)
2. `ISCC.exe inno_setup.iss` (Inno Setup) → erzeugt `dist-installer\Mathe_Tutor_Setup.exe`

Smoke-Test der EXE (headless): `test_exe_smoke.bat`

## Tabs

| Tab | Funktion |
|---|---|
| **📈 Funktionsplotter** | Funktionsterm eingeben (z. B. `2x^3 - x + 4`). Zeichnet Graph, 1. Ableitung, Stammfunktion (C=0), Nullstellen, Extrem-, Wendepunkte, Tangente. Live-Update. Checkbox **„Potenzen untereinander“**: stapelt x^n … x^1 in eigenen **quadratischen Panels** (oben höchster, unten niedrigster Exponent) mit gemeinsamer Y-Achse — so sieht man den Zusammenhang zwischen den Potenzen auf einen Blick. Der Plotter sitzt in einer ScrollArea (horizontal/vertikal scrollbar bei kleinem Fenster), minimale Fenstergroesse 800×600. **Zoom:** Slider (50–300 %) oder **STRG+Mausrad** auf dem Plot — die Panels bleiben dabei immer quadratisch, nie gestaucht. |
| **✏️ Übungen (NRW Abitur)** | 26 kuratierte Aufgaben aus der Datenbank `data/exercises.json`, gruppiert nach den 3 Inhaltsfeldern des NRW-Kernlehrplans (A: Analysis, G: Analytische Geometrie, S: Stochastik) mit Stufen EF/QP/LK und Schwierigkeit leicht/mittel/schwer. Links Themenbaum mit Filter, rechts Aufgabenkarte mit Fortschrittsbalken. Antwort wird mathematisch geprüft (sympy-Äquivalenz + Punkt-/Vektorlisten), KI-Lehrer gibt Feedback und Rechenweg. |
| **💬 KI-Chat** | Chat mit Blasen (rechts = Du, links = KI-Lehrer), „Tutor denkt nach…“-Anzeige, Verlauf. Freie Fragen zu Analysis, Geometrie, Stochastik mit Schritt-für-Schritt-Erklärungen. |

## NRW-Aufgabendatenbank

`data/exercises.json` enthält 26 schulrealistische Aufgaben, recherchiert und verifiziert gegen offizielle NRW-Quellen:

- **Kernlehrplan Mathematik GOSt 2023** (QUA-LiS / Lehrplannavigator NRW)
- **Zentralabitur-Vorgaben** (Standardsicherung.schulministerium.nrw.de): 2. Prüfungsteil = Analysis (B1/B2), Vektorielle Geometrie (B3), Stochastik (B4)

Inhaltsfelder: **A** Funktionen & Analysis (ganzrationale Funktionen, e-Funktion/ln, Integralrechnung), **G** Analytische Geometrie (Vektoren, Geraden, Ebenen, Abstände, Winkel, Spiegelungen), **S** Stochastik (Urnenmodelle, bedingte Wahrscheinlichkeit, Binomialverteilung, Hypothesentest, Normalverteilung, Konfidenzintervalle).

## Architektur

```
main.py                  Einstieg, 3 Tabs, zentrales Stylesheet
data/exercises.json      NRW-Abitur-Aufgabendatenbank (26 Aufgaben)
app/math/polynomial.py   Symbolische Mathe (sympy): Ableitung, Stammfunktion, Nullstellen, ...
app/tutor/answer_check.py  Mathematischer Antwortvergleich (Zahlen, Terme, Punkte, Vektoren)
app/tutor/exercise.py    Aufgabengenerator (alt) + Feedback-Prompts
app/tutor/exercise_db.py Loader + Filter für die JSON-Datenbank
app/tutor/opencode_client.py  OpenCode-CLI als Unterprozess (JSON-Stream)
app/tutor/tutor.py       Bewertung + KI-Feedback
app/gui/style.py         Zentrales QSS (dunkles Design, Chat-Bubbles, Karten)
app/gui/plotter_widget.py   Tab 1
app/gui/exercise_widget.py  Tab 2 (Themenbaum + Aufgabenkarte, KI-Call in QThread)
app/gui/chat_widget.py      Tab 3 (Chat-Bubbles, KI-Call in QThread)
```

KI-Schnittstelle: `opencode run --auto --format json` mit Prompt per stdin, Antwort als
JSON-Event-Stream (`{"type":"text",...}`). Siehe `docs/opencode_schnittstelle.md`.

## Tests

```powershell
python -m pytest tests/ -q
python -m pyflakes main.py app
```
