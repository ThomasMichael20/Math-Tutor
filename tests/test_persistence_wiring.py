"""TDD: Widgets stellen gespeicherten Zustand wieder her (über StateStore-Singleton)."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import app.state_store as ss
from app.gui.chat_widget import ChatWidget
from app.gui.exercise_widget import ExerciseWidget
from app.gui.plotter_widget import PlotterWidget
from app.state_store import StateStore

_app = QApplication.instance() or QApplication([])


@pytest.fixture
def store(tmp_path: Path, monkeypatch):
    """Leitet das State-Singleton auf eine Temp-Datei um."""
    s = StateStore(tmp_path / "state.json")
    monkeypatch.setattr(ss, "_store", s)
    # Widgets importieren get_state direkt — dort patchen wir den Verweis neu
    import app.gui.chat_widget as cw
    import app.gui.exercise_widget as ew
    import app.gui.plotter_widget as pw
    import main as main_mod

    for mod in (pw, cw, ew, main_mod):
        monkeypatch.setattr(mod, "get_state", lambda: s)
    return s


def test_plotter_stellt_powers_und_term_wieder_her(store):
    store.update(
        "plotter", {"term": "x^4 + 2x", "powers": True, "zoom": 150, "deriv": False}
    )
    w = PlotterWidget()
    assert w.input_edit.text() == "x^4 + 2x"
    assert w.chk_powers.isChecked() is True
    assert w.chk_deriv.isChecked() is False
    assert w.zoom_slider.value() == 150


def test_plotter_speichert_aenderungen(store):
    w = PlotterWidget()
    w.chk_powers.setChecked(True)
    w.input_edit.setText("x^5 - x")
    st = store.load()["plotter"]
    assert st["powers"] is True
    assert st["term"] == "x^5 - x"


def test_chat_verlauf_wird_gespeichert_und_wiederhergestellt(store):
    w = ChatWidget()
    # aktiven (ersten Seed-)Chat nutzen und Nachricht anhängen
    w._append_user("Hallo KI")
    w._append_assistant("Hallo Schüler!")
    saved = store.load()["chat"]
    active_id = saved["active_chat_id"]
    active_chat = next(c for c in saved["chats"] if c["id"] == active_id)
    assert active_chat["history"][-2]["text"] == "Hallo KI"

    w2 = ChatWidget()  # "Neustart"
    assert w2._active_chat_id == active_id
    texts = [t["text"] for t in w2._active_history()]
    assert "Hallo KI" in texts
    assert "Hallo Schüler!" in texts


def test_exercise_stellt_aufgabe_und_fortschritt_wieder_her(store):
    store.update(
        "exercise",
        {
            "current_id": "A1-1",
            "solved": ["A1-1"],
            "filter_diff": "mittel",
            "filter_stufe": "Alle Stufen",
        },
    )
    w = ExerciseWidget()
    assert w._current_db_ex is not None
    assert w._current_db_ex.aufgabe_id == "A1-1"
    assert "A1-1" in w._solved_ids
    assert w.tree.cmb_difficulty.currentText() == "mittel"


def test_exercise_speichert_bei_auswahl(store):
    w = ExerciseWidget()
    ex = w._db.all()[2]
    w._select_exercise_in_tree(ex.aufgabe_id)
    w._on_tree_selection()
    assert store.load()["exercise"]["current_id"] == ex.aufgabe_id
