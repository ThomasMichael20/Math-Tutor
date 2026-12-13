"""Gemeinsame Fixtures: State-Singleton auf Temp-Datei umleiten (Test-Isolation)."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import app.state_store as ss
from app.state_store import StateStore


@pytest.fixture(autouse=True)
def _isolated_state(tmp_path: Path, monkeypatch):
    """Jeder Test bekommt eine frische State-Datei — kein Einfluss echter App-Daten."""
    store = StateStore(tmp_path / "state.json")
    monkeypatch.setattr(ss, "_store", store)
    import app.gui.chat_widget as cw
    import app.gui.exercise_widget as ew
    import app.gui.plotter_widget as pw
    import main as main_mod

    for mod in (pw, cw, ew, main_mod):
        if hasattr(mod, "get_state"):
            monkeypatch.setattr(mod, "get_state", lambda: store)
    yield store


@pytest.fixture(autouse=True)
def _cleanup_qwidgets():
    """Qt-Widgets nach jedem Test explizit zerstören.

    Hintergrund (verifiziert): Werden QWidgets nur fallen gelassen (Referenz weg),
    zerstört der Python-GC sie evtl. erst nach dem QApplication-Teardown — das endet
    auf Windows sporadisch in rc=3221226505/3221225477 nach "N passed", obwohl alle
    Tests grün sind. deleteLater() + processEvents() direkt nach dem Test verhindert das.
    """
    yield
    app = QApplication.instance()
    if app is None:
        return
    for w in QApplication.topLevelWidgets():
        if not w.parent():
            w.deleteLater()
    app.processEvents()
