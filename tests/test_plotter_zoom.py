"""TDD-Tests für Zoom (Slider + STRG+Mausrad) und minimale Fenstergroesse."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QPoint

from app.gui.plotter_widget import PlotterWidget

_app = QApplication.instance() or QApplication([])


def _make_plotter() -> PlotterWidget:
    w = PlotterWidget()
    w.input_edit.setText("x^3 - 3x")
    w._on_plot()
    return w


def test_zoom_default_100_percent():
    w = _make_plotter()
    assert w._zoom == 1.0
    assert w.zoom_slider.value() == 100
    assert w.zoom_label.text() == "100 %"


def test_zoom_scales_figure_not_squishes():
    """Zoom 200 % verdoppelt die Figure in Pixeln — Panels bleiben quadratisch (kein Stauch)."""
    w = _make_plotter()
    w.chk_powers.setChecked(True)
    w._apply_zoom(2.0)
    fw, fh = w.fig.get_size_inches()
    assert abs(fw - 16.0) < 0.01
    assert abs(fh - 48.0) < 0.01  # 8in * 3 panels * 2 zoom
    assert w.canvas.minimumWidth() == int(16.0 * w.fig.dpi)
    for ax in w._axes:
        assert ax.get_box_aspect() == 1.0


def test_zoom_slider_sets_absolute():
    w = _make_plotter()
    w.zoom_slider.setValue(150)
    assert abs(w._zoom - 1.5) < 1e-9
    assert w.zoom_label.text() == "150 %"
    fw, _ = w.fig.get_size_inches()
    assert abs(fw - 12.0) < 0.01  # 8in * 1.5


def test_zoom_clamped():
    w = _make_plotter()
    w._apply_zoom(100.0)  # viel zu gross
    assert w._zoom == 3.0
    w._apply_zoom(0.001)
    assert w._zoom == 0.5


def test_zoom_wheel_ctrl_zooms():
    """STRG+Mausrad aendert den Zoom; normales Mausrad nicht."""
    from PySide6.QtGui import QWheelEvent
    w = _make_plotter()
    ev = QWheelEvent(QPoint(0, 0), QPoint(0, 0), QPoint(0, 0), QPoint(0, 120),
                     Qt.MouseButton.NoButton, Qt.KeyboardModifier.ControlModifier,
                     Qt.ScrollPhase.NoScrollPhase, False)
    w.wheelEvent(ev)
    assert w._zoom > 1.0
    ev2 = QWheelEvent(QPoint(0, 0), QPoint(0, 0), QPoint(0, 0), QPoint(0, 120),
                      Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                      Qt.ScrollPhase.NoScrollPhase, False)
    before = w._zoom
    w.wheelEvent(ev2)
    assert w._zoom == before  # ohne STRG kein Zoom


def test_min_window_size_800x600():
    from main import MainWindow
    win = MainWindow()
    _app.processEvents()  # QTimer.singleShot(0) im Chat abarbeiten, solange win lebt
    assert win.minimumWidth() == 800
    assert win.minimumHeight() == 600
    win.deleteLater()
    _app.processEvents()