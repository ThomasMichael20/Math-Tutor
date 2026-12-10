# Changelog

## 10.12.2026 (Zoom + minimale Fenstergroesse 800x600)

- `main.py`: minimale Fenstergroesse jetzt **800×600**.
- `app/gui/plotter_widget.py`: **Zoom-Regler** (Slider 50–300 %) in der Optionszeile plus
  **STRG+Mausrad** direkt auf dem Plot. Der Zoom skaliert die Figure selbst (scharfe Neuzeichnung),
  nie eine Stauchung — Panels bleiben durch `box_aspect(1)` immer quadratisch (gemessen: 1444×1444 px
  bei 200 %), bei zu kleinem Fenster erscheinen rechts/unten Scrollbalken.
- Tests: 77 (pytest) — inkl. 6 neuer fuer Zoom (Slider, STRG+Mausrad, Clamping, Quadratik) und 800×600.

## 10.12.2026 (Potenzen-Modus: quadratische Panels + ScrollArea + Bugfix)

- `app/gui/plotter_widget.py`: Plotter-Canvas sitzt in einer **QScrollArea** mit horizontaler und
  vertikaler Scrollbar (erscheinen, sobald das Fenster zu klein ist). Im Potenzen-Modus ist jedes
  Panel **echt quadratisch** (`set_box_aspect(1)`, z. B. 676×676 px), die Figure-Höhe skaliert mit
  dem Grad (8 in × n), Canvas-Mindestgröße wird synchron gesetzt.
- `app/math/polynomial.py`: **Bugfix** — `roots()` nutzte `sp.nroots`, das für manche Polynome
  (z. B. `x^5 + x`) `NoConvergence` wirft und `_on_plot` komplett blockierte. Fallback auf exaktes
  `sp.roots` eingebaut.
- Tests: 71 (pytest) — inkl. Tests für quadratische Panels, Figure-Höhe = 8in × n, ScrollArea und
  den nroots-Fallback.

## 10.12.2026 (Potenzen-Modus Plotter)

- `app/gui/plotter_widget.py`: neue Checkbox **„Potenzen untereinander (x^1 … x^n)“**. Wenn aktiv,
  zeichnet der Plotter statt einer Achse **n untereinander gestapelte Panels** (n = Grad der Funktion):
  oben `x^n`, unten `x^1`, mit **gemeinsamer durchgängiger Y-Achse** (`sharey=True`) und **eigener
  X-Achse pro Panel**. So sieht man direkt den Zusammenhang zwischen den Potenzen (z. B. x³ → Wendepunkt,
  x² → Scheitel, x¹ → Ursprung/Durchstoß der y-Achse). Umschalten und Grad-Wechsel bauen die Achsen live neu.
- Tests: 67 (pytest) — inkl. 8 neue für den Potenzen-Modus (Anzahl Achsen, Reihenfolge, sharey/sharex, Umschalten).

## 10.12.2026 (NRW-Abitur-Update)

- `data/exercises.json`: 26 kuratierte, schulrealistische Aufgaben aus den 3 NRW-Inhaltsfeldern
  (A Analysis, G Analytische Geometrie, S Stochastik), recherchiert gegen offizielle QUA-LiS-Quellen
  (Kernlehrplan GOSt 2023, Zentralabitur-Vorgaben ab 2026). Mit Stufe (EF/QP/LK), Schwierigkeit
  (leicht/mittel/schwer), Musterlösung, Rechenweg und Quellenvermerk pro Aufgabe.
- `app/tutor/exercise_db.py`: Loader + Validierung + Filter (Inhaltsfeld/Thema/Stufe/Schwierigkeit), Singleton `get_db()`.
- `app/tutor/answer_check.py`: erweitert um Vektorlisten `(a, b, c)` / `(a|b|c)` und Dezimalkomma in Klammern.
- `app/gui/style.py`: zentrales QSS — dunkles, modernes Design, Akzentfarbe Amber, Chat-Bubbles, Karten, gestaltete Tabs/Buttons/Inputs.
- `app/gui/chat_widget.py`: Chat-Redesign mit Bubbles (rechts = Du in Amber, links = KI-Lehrer dunkel),
  „Tutor denkt nach…“-Anzeige, Zeitstempel, Willkommensnachricht, ScrollArea.
- `app/gui/exercise_widget.py`: Zweispalten-Layout — links Themenbaum (Inhaltsfeld → Thema → Aufgabe)
  mit Schwierigkeits-/Stufen-Filter und Statistik, rechts Aufgabenkarte mit Badges, Frage, Funktion,
  Eingabe, „Antwort prüfen“ (sofort + KI-Feedback via OpenCode im Hintergrund), Fortschrittsbalken,
  aufklappbare Musterlösung, „Nächste Aufgabe“.
- `main.py`: Stylesheet geladen, größeres Fenster (1200×800), Emoji-Tab-Titel.
- `app/tutor/opencode_client.py`: Timeout von 120s auf 240s erhöht (erstes Modell-Laden dauert ~2 Min)
  und `subprocess.TimeoutExpired` wird sauber als `OpencodeError("Timeout …")` gewrappt statt als roher Traceback.
- Tests: 59 (pytest) — inkl. neuer Tests für exercise_db, Vektorlisten und Timeout-Wrapping; pyflakes sauber.

## 10.12.2026

- `start.bat`: Doppelklick-Start (`python main.py` + `pause`)
- `build_exe.bat`: PyInstaller-Build → `dist\Mathe_Tutor.exe` (onefile, windowed, 443 MB)
- `inno_setup.iss`: Inno-Setup-Skript für die Verteilung (Setup → `dist-installer\`)
- `test_exe_smoke.bat`: headless Smoke-Test der EXE
- README um Build/Verteilung ergänzt

## 09.12.2026

- Projekt fertiggestellt: GUI mit 3 Tabs (Plotter, Übungen, Chat)
- `app/math/polynomial.py`: sympy-basierte Analyse ganzrationaler Funktionen
  (Ableitung, Stammfunktion, Nullstellen, Extrem-/Wendepunkte, Symmetrie, Tangente)
- `app/tutor/answer_check.py`: mathematischer Antwortvergleich
- `app/tutor/exercise.py`: 7 Aufgabentypen mit Musterlösung und Rechenweg
- `app/tutor/opencode_client.py`: OpenCode v2.3.2 via `opencode run --auto --format json`,
  Prompt per stdin, JSON-Stream-Parsing (Weg B, siehe docs/opencode_schnittstelle.md)
- `app/tutor/tutor.py`: Bewertung + KI-Feedback (QThread in GUI)
- `main.py`: Einstiegspunkt, sauberes Beenden der Hintergrund-Threads
- Tests: 42 (pytest), pyflakes sauber
