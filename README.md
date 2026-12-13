# Mathe-Tutor — Analysis • Geometrie • Stochastik (NRW)

Lernprogramm für Schüler der gymnasialen Oberstufe (Sek II) mit GUI (PySide6) und KI-Nachhilfelehrer über OpenCode. Enthält eine kuratierte Datenbank mit 26 schulrealistischen NRW-Abitur-Aufgaben.

## Start (Entwicklung)

Doppelklick auf `start.bat` — oder:

```powershell
python main.py
```

Voraussetzungen: Python 3.12, `pip install -r requirements.txt`, `opencode` im PATH.

## Windows-EXE bauen & verteilen

`Windows-Setup erstellen.bat` ausführen → baut in einem Durchgang:

1. `dist\Mathe_Tutor.exe` (PyInstaller, eine Datei, GUI-Modus, `data\exercises.json` + `data\seed_chats.json` werden per `--add-data` eingebettet)
2. `dist\Mathe_Tutor_Setup_<Version>.exe` (Inno Setup via `ISCC.exe`, wird automatisch in Program Files gesucht)

Das Setup installiert ins normale Programmverzeichnis **`C:\Program Files\Mathe-Tutor`** (64-Bit, dafür wird Admin-Rechte-Ausführung verlangt, `PrivilegesRequired=admin`), legt Startmenü- und optional Desktop-Verknüpfungen an und ist deinstallierbar. Getestet wird das Setup silent: `Mathe_Tutor_Setup.exe /VERYSILENT` — inkl. Deinstallation (auch nach hart beendetem EXE-Lauf via taskkill).

## Logdateien (bei Fehlern)

Die App schreibt bei jedem Start eine Logdatei und loggt Fehler (inkl. unbehandelter Exceptions mit Traceback) dorthin:

- **Entwicklung** (`python main.py`): `<Projektordner>\logs\app_YYYYMMDD_HHMMSS.log`
- **Installierte EXE**: `%APPDATA%\Mathe-Tutor\logs\app_YYYYMMDD_HHMMSS.log` (also z. B. `C:\Users\<Name>\AppData\Roaming\Mathe-Tutor\logs\`)

Auf Konsole erscheinen Meldungen ab WARNING; alles ab DEBUG landet in der Datei.

Version fürs Setup: Umgebungsvariable `APP_VERSION`, sonst erstes Argument, sonst Abfrage (`Windows-Setup erstellen.bat 1.0.0`); das Skript erfindet nie eine Version.

Smoke-Test der EXE (headless): `test_exe_smoke.bat`

## Tabs

| Tab | Funktion |
|---|---|
| **📈 Funktionsplotter** | Funktionsterm eingeben (z. B. `2x^3 - x + 4`). Zeichnet Graph, 1. Ableitung, Stammfunktion (C=0), Nullstellen, Extrem-, Wendepunkte, Tangente. Live-Update. Checkbox **„Potenzen untereinander“**: stapelt x^n … x^1 in eigenen **quadratischen Panels** (oben höchster, unten niedrigster Exponent) mit gemeinsamer Y-Achse — so sieht man den Zusammenhang zwischen den Potenzen auf einen Blick. Der Plotter sitzt in einer ScrollArea (horizontal/vertikal scrollbar bei kleinem Fenster), minimale Fenstergroesse 800×600. **Zoom:** Slider (50–300 %) oder **STRG+Mausrad** auf dem Plot — die Panels bleiben dabei immer quadratisch, nie gestaucht. **Achsen:** x- und y-Achse sind immer beschriftet („x (Einheit)“ / „y (Einheit)“), und die Skalierung ist proportional (`aspect='equal'` + quadratische Panels): 1 Einheit auf der x-Achse ist genauso viele Pixel lang wie 1 Einheit auf der y-Achse — Kurven erscheinen so, wie man sie von Hand zeichnen würde. **Bezugslinien:** Koordinatenkreuz in jedem Panel als dickere Linien, y=0 gestrichelt durch alle Panels; **Nullstellen als blaue gestrichelte vertikale Linien in allen Panels** (ausgehend von der höchsten Potenz), Wendepunkte blau gepunktet — so sieht man den Zusammenhang über alle Potenzen/Ableitungen hinweg. |
| **✏️ Übungen (NRW Abitur)** | 26 kuratierte Aufgaben aus der Datenbank `data/exercises.json`, gruppiert nach den 3 Inhaltsfeldern des NRW-Kernlehrplans (A: Analysis, G: Analytische Geometrie, S: Stochastik) mit Stufen EF/QP/LK und Schwierigkeit leicht/mittel/schwer. Links Themenbaum mit Filter (zeigt bei aktivem Filter „(sichtbar/gesamt)“ an, z. B. „(0/5)“ statt „(5)“), rechts Aufgabenkarte mit Fortschrittsbalken. Antwort wird mathematisch geprüft (sympy-Äquivalenz + Punkt-/Vektorlisten), KI-Lehrer gibt Feedback und Rechenweg. |
| **💬 KI-Chat** | Chat mit Blasen (rechts = Du, links = KI-Lehrer), „Tutor denkt nach…“-Anzeige. **Links: Chat-Liste** aller Chats (Titel = gekürzte erste Frage, „+ Neuer Chat“, Rechtsklick → Chat löschen, aktiver Chat wird gespeichert und nach Neustart wiederhergestellt). **4 Beispiel-Chats mit Frage + fertiger KI-Antwort** stehen in der Liste (💸 Handy-Tarif & Datenvolumen, 📦 Snacks, Verpackungen & Pakete, ⛽ Sprit sparen beim Fahren, 🛍️ Eigene Sachen verkaufen — Antworten fest in `data/seed_chats.json` eingebettet, sofort sichtbar). Sie werden **einmalig** geladen: bei Neuinstallation und bei bestehenden Installationen werden sie an die eigenen Chats angehängt (gelöschte bleiben weg). Über der Eingabe gibt es **keine Quick-Fragen-Buttons** mehr — Eingabefeld steht direkt unter dem Chat-Verlauf. KI erklärt für junge Erwachsene (18–25): Schritt für Schritt, immer mit Rechenbeispiel und Alltags-/Wirtschaftsbezug. |

## Persistenz (alles wird gespeichert)

Beim Beenden bzw. bei jeder Änderung wird der Zustand in `state.json` gespeichert (in der EXE unter `%APPDATA%\Mathe-Tutor\`, im Entwicklungsmodus unter `.state\`) und beim nächsten Start wiederhergestellt:

- **Plotter:** letzter Funktionsterm, alle Checkboxen (inkl. „Potenzen untereinander“), Tangenten-x, Zoom
- **Übungen:** zuletzt gewählte Aufgabe, gelöste Aufgaben (Fortschritt), Schwierigkeits-/Stufen-Filter
- **Chat:** alle Chats (Liste + aktiver Chat + kompletter Verlauf je Chat); die 4 Seed-Beispielchats aus `data/seed_chats.json` werden einmalig angehängt (Neuinstallation und bestehende Installationen, Marker `seeds_loaded`); alte `state.json` mit einzelnem `chat.history` wird automatisch migriert
- **Fenster:** Größe und aktiver Tab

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
app/gui/chat_widget.py      Tab 3 (Chat-Liste links + Bubbles, KI-Call in QThread)
data/seed_chats.json        4 Beispiel-Chats (Frage + KI-Antwort) für die Neuinstallation
```

KI-Schnittstelle: `opencode run --auto --format json` mit Prompt per stdin, Antwort als
JSON-Event-Stream (`{"type":"text",...}`). Siehe `docs/opencode_schnittstelle.md`.

## Tests

```powershell
python -m pytest tests/ -q
python -m pyflakes main.py app
```
