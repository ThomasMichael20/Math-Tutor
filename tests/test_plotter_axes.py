"""TDD-Tests: Achsen immer beschriftet (x UND y) und proportionale Skalierung (gleiche Einheit)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.gui.plotter_widget import PlotterWidget

_app = QApplication.instance() or QApplication([])


def _make_normal() -> PlotterWidget:
    w = PlotterWidget()
    w.chk_powers.setChecked(False)
    w.input_edit.setText("x^3 - 3x")
    w._on_plot()
    return w


def test_normal_achsen_beschriftet():
    w = _make_normal()
    assert w.ax.get_xlabel() != ""
    assert w.ax.get_ylabel() != ""


def test_normal_proportional_box_und_equal_aspect():
    """Panel quadratisch UND aspect 'equal' -> 1 Einheit x = 1 Einheit y in Pixeln."""
    w = _make_normal()
    assert w.ax.get_box_aspect() == 1.0
    assert float(w.ax.get_aspect()) == 1.0  # 'equal'


def _make_powers(n_term: str = "x^3") -> PlotterWidget:
    w = PlotterWidget()
    w.input_edit.setText(n_term)
    w.chk_powers.setChecked(True)
    w._on_plot()
    return w


def test_powers_jedes_panel_achsen_beschriftet():
    w = _make_powers("x^3")
    assert len(w._axes) == 3
    for ax in w._axes:
        assert ax.get_xlabel() != "", "x-Achse fehlt in einem Panel"
        assert ax.get_ylabel() != "", "y-Achse fehlt in einem Panel"


def test_powers_gleiche_limits_pro_panel():
    """xlim == ylim in jedem Panel -> gleiche Einheit auf beiden Achsen."""
    w = _make_powers("x^3")
    for ax in w._axes:
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        assert (x1 - x0) == (y1 - y0), f"Bereich x={x1 - x0} != y={y1 - y0}"
        assert ax.get_box_aspect() == 1.0
        assert float(ax.get_aspect()) == 1.0
