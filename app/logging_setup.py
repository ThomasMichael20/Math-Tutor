"""Zentrales Logging für Mathe-Tutor.

Log-Pfade (wichtig für Fehlersuche — bei "schick mir die Logs" diese Dateien):

- Entwicklung (python main.py):  <Projektordner>\\logs\\app_YYYYMMDD_HHMMSS.log
- Installierte EXE:               %APPDATA%\\Mathe-Tutor\\logs\\app_YYYYMMDD_HHMMSS.log

Jeder Programmstart erzeugt eine neue Logdatei (app_<Zeitstempel>.log).
Unbehandelte Exceptions landen zusätzlich im Log (sys.excepthook).
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime
from pathlib import Path

LOG_DIR_NAME = "logs"
LOG_FILE_PREFIX = "app_"


def log_dir() -> Path:
    """Verzeichnis für Logdateien: Dev = Projekt\\logs, EXE = %APPDATA%\\Mathe-Tutor\\logs."""
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("APPDATA", Path.home())) / "Mathe-Tutor"
    else:
        base = Path(__file__).resolve().parents[1]
    d = base / LOG_DIR_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def setup_logging() -> Path:
    """Konfiguriert Root-Logger (Datei + Konsole) und Excepthook. Gibt Logdatei zurück."""
    path = log_dir() / f"{LOG_FILE_PREFIX}{datetime.now():%Y%m%d_%H%M%S}.log"

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    # Vorherige Handler entfernen (z. B. bei erneutem Aufruf in Tests)
    for h in list(root.handlers):
        root.removeHandler(h)

    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

    fh = logging.FileHandler(path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    root.addHandler(fh)

    sh = logging.StreamHandler()
    sh.setLevel(logging.WARNING)
    sh.setFormatter(fmt)
    root.addHandler(sh)

    def _excepthook(exc_type, exc_value, exc_tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        logging.getLogger(__name__).critical(
            "Unbehandelte Exception", exc_info=(exc_type, exc_value, exc_tb)
        )

    sys.excepthook = _excepthook

    logging.getLogger(__name__).info("Logging gestartet -> %s", path)
    return path
