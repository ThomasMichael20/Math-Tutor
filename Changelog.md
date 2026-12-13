# Changelog

## 12.12.2026 (Quick-Fragen-Buttons über der Chat-Eingabe entfernt)

  - Der „⚡ Wofür sind Extremwertaufgaben?…“-Button über der Eingabezeile ist weg
    (vom User nicht gewünscht). `QUICK_QUESTIONS` bleibt als Datenquelle erhalten,
    `_on_quick` und das Button-Layout wurden entfernt. Neuer Chat zeigt nur noch
    die Willkommens-Bubble, Eingabefeld steht direkt unter dem Verlauf.
    Test: `test_quick_question_buttons_nicht_sichtbar`. README angepasst.

## 12.12.2026 (Bugfix: 'NoneType has no attribute splitlines' bei OpenCode-Fehlern)

  - `app/tutor/opencode_client.py`: `proc.stdout`/`proc.stderr` können `None` sein
    (kaputte Pipe bei `text=True`) — das warf `AttributeError: 'NoneType' object has
    no attribute 'splitlines'`, das im Chat als „Unerwarteter Fehler" erschien.
    Jetzt werden `stdout`/`stderr` vor Verwendung auf `""` normalisiert; alle Fehler
    landen als `OpenCodeError` mit Log-Eintrag. Neuer Regression-Test
    `test_ask_stdout_none_raises_opencodeerror`. Echter Lauf verifiziert:
    `ask("Antworte nur mit dem Wort: OK")` → Antwort „OK".

## 12.12.2026 (Neuer Chat startet leer — Regression-Test gegen vorbefüllten Prompt)

  - Klarstellung per Test: „+ Neuer Chat" legt einen **leeren** Chat an
    (`history == []`, Eingabefeld leer). Der Quick-Fragen-Text kam nicht aus dem
    Code, sondern aus einem defekten Eintrag im lokalen `.state\state.json`
    (Quick-Frage war dort 3× als Verlauf gespeichert) — State bereinigt,
    Backup als `.state\state-<Zeitstempel>.bak`. Test in
    `tests/test_chat_history.py::test_neuer_chat_legt_leeren_chat_an_und_aktiviert_ihn`
    prüft jetzt explizit leere History + leeres Eingabefeld.

## 12.12.2026 (Setup nach Program Files + Logdateien bei Fehlern)

  - Setup installiert jetzt ins **normale Programmverzeichnis**: `inno_setup.iss` auf
    `DefaultDirName={commonpf64}\Mathe-Tutor` + `PrivilegesRequired=admin`
    umgestellt → 64-Bit-Setup installiert nach `C:\Program Files\Mathe-Tutor`
    (Admin-Ausführung wie bei anderen Programmen, nicht mehr ins Benutzerprofil).
  - Neu: **Logdateien bei Fehlern** — `app/logging_setup.py` konfiguriert Root-Logger
    (Datei DEBUG + Konsole WARNING) und `sys.excepthook` (unbehandelte Exceptions mit
    Traceback ins Log). Jeder Start erzeugt `app_YYYYMMDD_HHMMSS.log`:
    Dev (`python main.py`) → `<Projektordner>\logs\`, installierte EXE →
    `%APPDATA%\Mathe-Tutor\logs\`. `main.py` startet Logging vor Qt, Chat-Worker loggt
    OpenCode- und unerwartete Fehler. Tests in `tests/test_logging_setup.py`.
  - README.md: Installationsordner + Log-Pfade dokumentiert.

## 12.12.2026 (Windows-Setup erstellen.bat + inno_setup.iss aktualisiert, Setup in dist\)

 - Neu: **`Windows-Setup erstellen.bat`** (Projekt-Root, nach Template): baut in einem
   Durchgang `dist\Mathe_Tutor.exe` (PyInstaller onefile/windowed, `--add-data "data;data"`
   → `exercises.json` + `seed_chats.json` in der EXE) und danach
   `dist\Mathe_Tutor_Setup_<Version>.exe` (Inno Setup 7, ISCC.exe wird in Program Files
   gesucht). Version kommt aus `APP_VERSION` / Argument 1 / Abfrage — wird nie erfunden.
 - `inno_setup.iss` aktualisiert: `OutputDir=dist` (Setup landet wie gewünscht im
   dist-Verzeichnis, nicht mehr in dist-installer\), `AppVersion` per `/DAppVersion=...`
   überschreibbar (Default 1.0.0 via `#ifndef`), `ArchitecturesInstallIn64BitMode=x64os`
   (x64 deprecated in Inno 7.1.1, Warnung entfernt), Kopfkommentar angepasst.
 - Verifiziert (real gebaut + getestet): PyInstaller rc=0 (dist\Mathe_Tutor.exe 442 MB),
   ISCC rc=0 (dist\Mathe_Tutor_Setup_1.0.0.exe 440 MB), silent Install rc=0,
   installierte EXE headless 20–25 s stabil (kein Absturz), silent Deinstall rc=0 —
   auch nach hartem `taskkill /F` der laufenden EXE (worst case) wird die EXE sauber
   entfernt. Hinweis: `uninsneveruninstall` wurde getestet und wieder entfernt — damit
   blieb die EXE bei gekilltem Prozess liegen; ohne Flag + Windows-Retry-Mechanismus
   wird sie zuverlässig gelöscht.
 - README.md: Build-Abschnitt auf `Windows-Setup erstellen.bat` umgestellt.

## 12.12.2026 (Chat-Historie links + 4 Beispiel-Chats bei Neuinstallation)

 - Neu: **linke Chat-Liste** im Chat-Tab (`ChatWidget` zweispaltig via QSplitter): links
   `QListWidget` mit allen Chats (Titel = gekürzte erste Frage, ToolTip = ganze Frage),
   „+ Neuer Chat" legt leeren Chat an (ans Ende, wird aktiv), Rechtsklick auf Eintrag →
   „🗑 Chat löschen" (mit Bestätigungsdialog; letzter Chat wird automatisch durch einen
   neuen leeren ersetzt). Selektieren lädt den Verlauf rechts (Bubbles) neu; aktiver Chat
   wird persistiert und nach Neustart wiederhergestellt.
 - Neu: **4 Beispiel-Chats** — fest eingebettet in
   `data/seed_chats.json` (Frage + komplette KI-Antwort, einmalig mit OpenCode generiert,
   UTF-8-korrekt): 💸 Handy-Tarif & Datenvolumen, 📦 Snacks, Verpackungen & Pakete,
   ⛽ Sprit sparen beim Fahren, 🛍️ Eigene Sachen verkaufen (Vinted/Flohmarkt,
   Preis-Absatz-Funktion). Antworten stehen sofort als Text drin, kein Warten.
 - State-Modell: `chat` wird zu `{"chats": [...], "active_chat_id": ..., "seeds_loaded": ...}`.
   `StateStore.load()` migriert alte `state.json` mit `chat.history` automatisch in einen
   Chat und entfernt den Alt-Key. **Seed-Chats werden einmalig angehängt** — sowohl bei
   frischer Installation als auch bei bestehenden Installationen (Marker `seeds_loaded`);
   eigene Chats bleiben vorne, gelöschte Seed-Chats kommen nicht wieder. EXE-kompatibel
   über `sys._MEIPASS/data`.
 - Quick-Button fügt Frage+Antwort jetzt in den **aktiven** Chat ein; erster Eintrag
   setzt den Chat-Titel auf die gekürzte Frage.
 - Tests: neu `tests/test_chat_history.py` (Seed bei Fresh-Install inkl. Themen/Fragen
   der 4 vorgegebenen Beispiel-Chats, Migration Alt-State, neuer Chat/Wechsel/
   Löschen/letzter Chat, Persistenz über „Neustart'); `test_state_store.py`,
   `test_persistence_wiring.py`, `test_chat_quick_questions.py` an neues Chat-Modell
   angepasst, Seed-Anzahl 3 → 4, plus Tests: Seeds werden bestehenden Installationen
   einmalig angehängt (kein Duplikat nach Neustart, gelöschte Seeds bleiben weg).
   Volle Suite grün (118 passed, rc=0), pyflakes sauber,
   Offscreen-Check (Seed-Liste, Wechsel, Löschen, Neustart, Migration, echte state.json
   mit 1 Chat → 5 Chats) OK, sichtbarer Start `python main.py` in neuer Konsole OK
   (Fenster im Vordergrund).

## 11.12.2026 (Quick-Fragen zeigen Frage + Beispiel-Antwort; Test-Cleanup gegen Qt-Crash)

- Quick-Fragen im Chat sind jetzt Frage+Antwort-Paare (`QUICK_QUESTIONS` als Dicts mit
  `question`/`demo_answer`): Klick zeigt Frage UND fertige Musterantwort sofort an
  (Handyvertrag-Beispiel: G(x) = -0,01x^2 + 3x - 50, Maximum bei x=150, G(150)=175 EUR),
  ohne OpenCode-Aufruf — Eingabe bleibt bedienbar. Paar wird wie normaler Verlauf
  persistiert und nach Neustart wiederhergestellt.
- Fix Test-Infrastruktur: verwaiste Top-Level-QWidgets crashiten den pytest-Prozess auf
  Windows sporadisch nach grünem Lauf (rc=3221226505/3221225477 — GC zerstört Widgets
  erst nach QApplication-Teardown). conftest-Fixture `_cleanup_qwidgets` zerstört jetzt
  per deleteLater()+processEvents() nach jedem Test. 3 volle Läufe: 107 passed, rc=0.
- Tests: 107 (neu `tests/test_conftest_widget_cleanup.py` 2; Quick-Question-Tests auf
  Frage+Antwort-Paar umgestellt). pyflakes rc=0; sichtbarer App-Start OK.

## 11.12.2026 (Bugfix: Gefilterte Themen zeigten irreführende Gesamtzahl)

- Bug: Mit persistiertem Stufen-Filter (z. B. „LK") zeigte das Thema
  „Ganzrationale Funktionen (EF) (5)" weiterhin „(5)", obwohl alle 5 EF-Aufgaben
  ausgeblendet waren — Aufgabenliste erschien leer. Reproduziert offscreen (0/5 sichtbar).
- Fix `app/gui/exercise_widget.py` (`TopicTree`): Basis-Text ohne Zahl in eigener
  Datenrolle; nach jedem Filterlauf zeigt das Label „(sichtbar/gesamt)", z. B. „(0/5)";
  ungefiltert weiterhin „(N)". Gilt für Themen UND Inhaltsfelder (aggregiert).
- Tests: 104 (neu `tests/test_exercise_tree_filter.py` 4 — ROT vor Fix, GRÜN nach Fix);
  volle Suite grün, pyflakes sauber; Offscreen-Check gegen echten `.state/state.json` OK.

## 11.12.2026 (Persistenz + Plotter-Bezugslinien)

- Neu `app/state_store.py` (`StateStore`, JSON unter `%APPDATA%\Mathe-Tutor\state.json`
  in der EXE, sonst `.state/state.json` im Projekt): speichert Plotter (Term, alle
  Checkboxen inkl. Potenzen-Modus, Tangenten-x, Zoom), Übungen (gewählte Aufgabe,
  gelöste IDs, Filter), Chat-Verlauf, Fenster (Größe + aktiver Tab). Atomares Schreiben
  (tmp + replace), Laden mit Default-Merge, korrupte Datei -> Default.
- Verdrahtung: `plotter_widget.py` (lädt/speichert bei jeder Änderung),
  `exercise_widget.py` (lädt Fortschritt/Filter/letzte Aufgabe, `_select_exercise_in_tree`
  vereinheitlicht), `chat_widget.py` (Verlauf laden/speichern), `main.py` (Fenster + Tab).
- Plotter: Koordinatenkreuz in jedem Panel als dickere Linien (lw 1.8), y=0 gestrichelt
  (lw 1.5, `--`) durch alle Panels; Nullstellen als blaue gestrichelte vertikale Linien
  (`#2196F3`, `--`) in ALLEN Panels (ausgehend von höchster Potenz), Wendepunkte blau
  gepunktet (`:`). Normal-Modus ebenso.
- Tests: 100 (neu: `test_state_store.py` 5, `test_persistence_wiring.py` 5,
  `test_plotter_bezugslinien.py` 6, `test_plotter_zoom_maasstab.py` 3 — Regression:
  px/Einheit x == y bei Zoom 50–300 % und STRG+Mausrad, Normal + Potenzen;
  `tests/conftest.py` isoliert State pro Test) — gruen;
  pyflakes sauber; E2E-Persistenz (schreiben -> Neustart -> alles wiederhergestellt) OK.
  Zoom-Messung: ratio px/x zu px/y = 1.0000 in allen Modi/Zoomstufen.

## 11.12.2026 (Plotter: Achsen beschriftet + proportionale Skalierung)

- `app/gui/plotter_widget.py`: x- UND y-Achse werden in jedem Panel beschriftet
  („x (Einheit)“ / „y (Einheit)“) — auch im Potenzen-Modus in jedem der n Panels.
- Proportionale Darstellung sichergestellt: `set_box_aspect(1)` + `set_aspect("equal")`
  im Normal-Modus und in jedem Potenzen-Panel; Potenzen-Panels bekommen gleiche
  quadratische Limits (xlim == ylim = ±5,5). Gemessen: Pixel pro Einheit x == y
  (Normal 10,71/10,71, Potenzen 61,41/61,41 je Panel) — Kurven erscheinen unverzerrt.
- Tests: 85 (4 neue in `tests/test_plotter_axes.py`) — gruen; pyflakes sauber.

## 10.12.2026 (Fertigstellung: Konsistenz-Fixes, echter OpenCode-Lauf, Doku)

- `app/tutor/opencode_client.py`: Session-IDs beginnen jetzt mit `ses_` (OpenCode erwartet
  dieses Präfix — ohne stürzt `opencode run` mit Exit 1 ab). PowerShell-Aufruf um
  `-NonInteractive` ergänzt. Fehlermeldung enthält jetzt den JSON-Fehler-Event aus stdout.
  Echter Lauf verifiziert: `ask("Antworte nur mit: OK-Feedback")` → `'OK-Feedback'`,
  Folgeaufruf in derselben Session → Session bleibt erhalten.
- `app/tutor/exercise.py`: an die erwartete Schnittstelle angepasst (`Exercise`-Dataclass,
  `generate_exercises()` mit 7 Typen, `build_feedback_prompt()`), Referenztangente
  sauber als `y = 0x - 2` formatiert.
- `app/tutor/answer_check.py`: führendes `y =` bei Tangentengleichungen wird auf beiden
  Seiten entfernt (`y = -2` matcht `y = 0x - 2`). Tests ergänzt.
- `app/tutor/tutor.py`, `app/gui/chat_widget.py`: Import/Name auf `OpenCodeError` vereinheitlicht,
  `ask()` liefert `(text, session_id)` — Aufrufer angepasst.
- Verifikation: 77 pytest grün, pyflakes sauber, GUI-Smoke headless (3 Tabs, Plotter zeichnet,
  DB lädt 26 Aufgaben, Chat-Quick-Buttons), echter OpenCode-End-to-End-Lauf grün.

## 10.12.2026 (Chat: Quick-Fragen + Erklärstil für junge Erwachsene)

- `app/gui/chat_widget.py`: Quick-Frage-Buttons über der Eingabezeile
  (aktuell: „Wofür sind Extremwertaufgaben?“ mit Alltagsbeispiel Handyvertrag).
  Klick sendet die Frage sofort als Chat-Nachricht.
- System-Prompt erweitert: Zielgruppe junger Erwachsener (18-25), jede Erklärung
  mit konkretem Rechenbeispiel (Zahlen einsetzen) und Alltags-/Wirtschaftsbezug
  (z. B. Kostenfunktion K(m) = Grundgebuehr + Minutenpreis, Extremum berechnen).
- Tests: 81 (4 neue in `tests/test_chat_quick_questions.py`) — gruen; pyflakes sauber.

## 10.12.2026 (EXE/Setup-Build + Setup-Test)

- `app/tutor/exercise_db.py`: Pfad zur Aufgabendatenbank nutzt in der PyInstaller-EXE
  `sys._MEIPASS` (gefreezte Bundle-Daten), im Entwicklungsmodus weiterhin Projekt-Root.
- `build_exe.bat`: packt `data\exercises.json` per `--add-data "data;data"` in die EXE und
  ruft danach automatisch `ISCC.exe inno_setup.iss` auf (Suche in Inno Setup 7/6 unter
  Program Files) → `dist-installer\Mathe_Tutor_Setup.exe`.
- `inno_setup.iss`: `PrivilegesRequired=lowest` (Setup laeuft auch ohne Admin ins
  Benutzerprofil, silent testbar), ultra64-Kompression, "nach Installation starten"-Option.
- Setup getestet: silent installieren, installierte EXE headless starten, silent deinstallieren.
- Tests: 77 (pytest) — gruen; pyflakes sauber; GUI offscreen gestartet, DB laedt 26 Aufgaben.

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
