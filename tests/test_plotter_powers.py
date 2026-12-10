"""TDD-Tests für den Potenzen-Modus des Plotter-Widgets (ohne GUI-Eventloop)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.gui.plotter_widget import PlotterWidget

_app = QApplication.instance() or QApplication([])


def _make_plotter() -> PlotterWidget:
    w = PlotterWidget()
    w.input_edit.setText("x^3 - 3x")
    w._on_plot()
    return w


def test_normal_mode_single_axis():
    w = _make_plotter()
    assert not w.chk_powers.isChecked()
    w._redraw()
    assert len(w._axes) == 1


def test_powers_mode_creates_n_axes_for_degree_3():
    w = _make_plotter()
    w.chk_powers.setChecked(True)  # triggert _on_powers_toggle -> rebuild + redraw
    assert len(w._axes) == 3


def test_powers_mode_top_is_highest_exponent_bottom_is_x1():
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    titles = [ax.get_title() for ax in w._axes]
    # Panel 0 = oben = x^3, letzter = unten = x^1
    assert titles[0] == "y = x^3"
    assert titles[-1] == "y = x^1"
    assert titles[1] == "y = x^2"


def test_powers_mode_shared_y_axis():
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    # sharey=True: alle Achsen teilen sich die y-Achse
    for ax in w._axes[1:]:
        assert ax.get_shared_y_axes().joined(ax, w._axes[0])


def test_powers_mode_separate_x_axes():
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    # sharex=False: eigene X-Achse pro Panel
    for ax in w._axes[1:]:
        assert not ax.get_shared_x_axes().joined(ax, w._axes[0])


def test_powers_mode_degree_2():
    w = PlotterWidget()
    w.input_edit.setText("x^2 - 4")
    w._on_plot()
    w.chk_powers.setChecked(True)
    assert len(w._axes) == 2
    assert w._axes[0].get_title() == "y = x^2"
    assert w._axes[1].get_title() == "y = x^1"


def test_toggle_back_to_normal():
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    assert len(w._axes) == 3
    w.chk_powers.setChecked(False)
    assert len(w._axes) == 1


def test_new_function_in_powers_mode_rebuilds():
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    assert len(w._axes) == 3
    w.input_edit.setText("x^4 + 2x")
    w._on_plot()
    assert len(w._axes) == 4
    assert w._axes[0].get_title() == "y = x^4"
    assert w._axes[-1].get_title() == "y = x^1"


def test_powers_mode_panels_are_square():
    """Jedes Panel im Potenzen-Modus muss quadratisch sein (box_aspect == 1)."""
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    for ax in w._axes:
        assert ax.get_box_aspect() == 1.0


def test_powers_mode_figure_height_scales_with_n():
    """Figure-Hoehe = 8in * n, damit jedes Panel quadratisch bleibt."""
    w = _make_plotter()  # Grad 3
    w.chk_powers.setChecked(True)
    h3 = w.fig.get_size_inches()[1]
    assert abs(h3 - 8 * 3) < 0.01
    w.input_edit.setText("x^5 + x")
    w._on_plot()
    h5 = w.fig.get_size_inches()[1]
    assert abs(h5 - 8 * 5) < 0.01


def test_canvas_in_scrollarea():
    """Der Canvas sitzt in einer ScrollArea mit Scrollbars bei Bedarf (horizontal+vertikal)."""
    from PySide6.QtWidgets import QScrollArea
    w = _make_plotter()
    assert isinstance(w.scroll, QScrollArea)
    assert w.scroll.widget() is w.canvas