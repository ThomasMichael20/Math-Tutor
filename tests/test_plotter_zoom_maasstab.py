"""TDD-Regression: Zoom darf den Massstab x!=y nicht zerstoeren (ratio muss 1.0 bleiben)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.gui.plotter_widget import PlotterWidget

_app = QApplication.instance() or QApplication([])


def _px_per_unit(ax):
    trans = ax.transData
    p0 = trans.transform((0, 0))
    p1 = trans.transform((1, 0))
    p2 = trans.transform((0, 1))
    return abs(p1[0] - p0[0]), abs(p2[1] - p0[1])


def _check_ratio(w):
    w.show()
    _app.processEvents()
    w.canvas.draw()
    _app.processEvents()
    for ax in w._axes if len(w._axes) > 1 else [w.ax]:
        px_x, px_y = _px_per_unit(ax)
        assert px_x > 0 and px_y > 0
        assert abs(px_x - px_y) / px_x < 0.02, (
            f"Zoom verzerrt: px/x={px_x:.2f} px/y={px_y:.2f}"
        )
    w.close()


def test_zoom_slider_kein_maasstabsbruch_normal():
    w = PlotterWidget()
    w.chk_powers.setChecked(False)
    w.input_edit.setText("x^3 - 3x")
    w._on_plot()
    for z in (50, 150, 200, 300):
        w.zoom_slider.setValue(z)
        _app.processEvents()
        _check_ratio(w)


def test_zoom_mausrad_kein_maasstabsbruch_normal():
    w = PlotterWidget()
    w.chk_powers.setChecked(False)
    w.input_edit.setText("x^3 - 3x")
    w._on_plot()
    for _ in range(5):
        w._apply_zoom(1.15)
    _check_ratio(w)
    for _ in range(4):
        w._apply_zoom(1 / 1.15)
    _check_ratio(w)


def test_zoom_kein_maasstabsbruch_powers():
    w = PlotterWidget()
    w.input_edit.setText("x^3 - 3x")
    w.chk_powers.setChecked(True)
    w._on_plot()
    for z in (50, 175, 300):
        w.zoom_slider.setValue(z)
        _app.processEvents()
        _check_ratio(w)
