"""TDD: Gefilterte Themen/Inhaltsfelder zeigen sichtbare/gesamte Anzahl im Label.

Bug: Mit persistiertem Stufen-Filter "LK" zeigte "Ganzrationale Funktionen (EF) (5)"
weiter (5), hatte aber 0 sichtbare Aufgaben — die 5 EF-Aufgaben wurden stumm ausgeblendet.
"""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import app.state_store as ss
from app.gui.exercise_widget import ExerciseWidget
from app.state_store import StateStore

_app = QApplication.instance() or QApplication([])
UR = Qt.ItemDataRole.UserRole


@pytest.fixture
def store(tmp_path: Path, monkeypatch):
    s = StateStore(tmp_path / "state.json")
    monkeypatch.setattr(ss, "_store", s)
    import app.gui.exercise_widget as ew

    monkeypatch.setattr(ew, "get_state", lambda: s)
    return s


def _find_thema(tree, tid):
    def walk(item):
        for i in range(item.childCount()):
            ch = item.child(i)
            d = ch.data(0, UR)
            if d and d[0] == "thema" and d[1] == tid:
                return ch
            r = walk(ch)
            if r:
                return r
        return None

    for i in range(tree.topLevelItemCount()):
        r = walk(tree.topLevelItem(i))
        if r:
            return r
    return None


def _visible_children(item):
    return [
        item.child(i) for i in range(item.childCount()) if not item.child(i).isHidden()
    ]


def test_thema_zeigt_sichtbar_von_gesamt_bei_stufenfilter(store):
    """ROT->GRÜN: A1 bei Filter LK zeigt (0/5), nicht (5)."""
    store.update(
        "exercise",
        {"current_id": None, "solved": [], "filter_diff": "Alle", "filter_stufe": "LK"},
    )
    w = ExerciseWidget()
    a1 = _find_thema(w.tree, "A1")
    assert a1 is not None
    assert len(_visible_children(a1)) == 0
    assert "(0/5)" in a1.text(0), a1.text(0)


def test_alle_stufen_zeigt_volle_anzahl(store):
    w = ExerciseWidget()
    a1 = _find_thema(w.tree, "A1")
    assert len(_visible_children(a1)) == 5
    assert a1.text(0).endswith("(5)"), a1.text(0)


def test_inhaltsfeld_aggregiert_sichtbare_aufgaben(store):
    """Inhaltsfeld A: 13 gesamt, bei LK sichtbar A2(5)+A3(3) = 8."""
    store.update(
        "exercise",
        {"current_id": None, "solved": [], "filter_diff": "Alle", "filter_stufe": "LK"},
    )
    w = ExerciseWidget()
    a = w.tree.topLevelItem(0)
    assert "(8/13)" in a.text(0), a.text(0)


def test_filter_zurueck_auf_alle_zeigt_vollstaendige_zahl(store):
    store.update(
        "exercise",
        {"current_id": None, "solved": [], "filter_diff": "Alle", "filter_stufe": "LK"},
    )
    w = ExerciseWidget()
    w.tree.cmb_stufe.setCurrentText("Alle Stufen")
    a1 = _find_thema(w.tree, "A1")
    assert len(_visible_children(a1)) == 5
    assert a1.text(0).endswith("(5)"), a1.text(0)
    a = w.tree.topLevelItem(0)
    assert a.text(0).endswith("(13)"), a.text(0)
