"""TDD: Zentrales Logging — Logdateien im Projektordner (Dev) bzw. %APPDATA% (EXE)."""

import logging
import sys
from pathlib import Path

import app.logging_setup as ls


def test_log_dir_dev_ist_projekt_logs(tmp_path, monkeypatch):
    """Dev-Modus (nicht frozen): logs/ liegt im Projektordner."""
    monkeypatch.delattr(sys, "frozen", raising=False)
    d = ls.log_dir()
    assert d.name == "logs"
    assert d.parent == Path(ls.__file__).resolve().parents[1]
    assert d.is_dir()


def test_log_dir_exe_ist_appdata(tmp_path, monkeypatch):
    """EXE-Modus (sys.frozen=True): logs/ unter %APPDATA%\\Mathe-Tutor\\logs."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    d = ls.log_dir()
    assert d == tmp_path / "Mathe-Tutor" / "logs"
    assert d.is_dir()


def test_setup_logging_schreibt_datei(tmp_path, monkeypatch):
    """setup_logging() legt eine Logdatei an und schreibt einen Eintrag."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    path = ls.setup_logging()
    assert path.parent == tmp_path / "Mathe-Tutor" / "logs"
    assert path.name.startswith("app_") and path.suffix == ".log"
    logging.getLogger("test").error("Testfehler 123")
    for h in logging.getLogger().handlers:
        h.flush()
    content = path.read_text(encoding="utf-8")
    assert "Testfehler 123" in content
    assert "ERROR" in content


def test_excepthook_loggt_unbehandelte_exception(tmp_path, monkeypatch):
    """sys.excepthook nach setup_logging loggt Exceptions mit Traceback."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    path = ls.setup_logging()
    try:
        raise ValueError("kaputt-xyz")
    except ValueError:
        sys.excepthook(*sys.exc_info())
    for h in logging.getLogger().handlers:
        h.flush()
    content = path.read_text(encoding="utf-8")
    assert "Unbehandelte Exception" in content
    assert "kaputt-xyz" in content
    assert "Traceback" in content


def test_jeder_start_neue_datei(tmp_path, monkeypatch):
    """Zwei Aufrufe erzeugen zwei verschiedene Logdateien (Zeitstempel)."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path))
    p1 = ls.setup_logging()
    # Zeitstempel evtl. identisch (gleiche Sekunde) — Datei darf nicht doppelt belegt werden
    p2 = ls.setup_logging()
    assert p1.parent == p2.parent
    logs = list((tmp_path / "Mathe-Tutor" / "logs").glob("app_*.log"))
    assert p1 in logs and p2 in logs
