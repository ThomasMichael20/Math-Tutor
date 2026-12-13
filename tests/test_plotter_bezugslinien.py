"""TDD: Koordinatenkreuz dick, y=0 gestrichelt, blaue gestrichelte Linien für Nullstellen/Wendepunkte."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.gui.plotter_widget import PlotterWidget

_app = QApplication.instance() or QApplication([])


def _make_normal(term="x^3 - 3x") -> PlotterWidget:
    w = PlotterWidget()
    w.chk_powers.setChecked(False)
    w.input_edit.setText(term)
    w._on_plot()
    return w


def _make_powers(term="x^3") -> PlotterWidget:
    w = PlotterWidget()
    w.input_edit.setText(term)
    w.chk_powers.setChecked(True)
    w._on_plot()
    return w


def _axhline_styles(ax):
    """Alle horizontalen Linien (y=const) mit Stil."""
    out = []
    for line in ax.get_lines():
        xdata = line.get_xdata()
        ydata = line.get_ydata()
        if len(set(ydata)) == 1 and xdata[0] != xdata[-1]:
            out.append((float(ydata[0]), line.get_linewidth(), line.get_linestyle()))
    return out


def _axvline_styles(ax):
    """Alle vertikalen Linien (x=const) mit Stil."""
    out = []
    for line in ax.get_lines():
        xdata = line.get_xdata()
        ydata = line.get_ydata()
        if len(set(xdata)) == 1 and ydata[0] != ydata[-1]:
            out.append(
                (
                    float(xdata[0]),
                    line.get_linewidth(),
                    line.get_linestyle(),
                    line.get_color(),
                )
            )
    return out


def test_normal_koordinatenkreuz_dick():
    w = _make_normal()
    h = _axhline_styles(w.ax)
    v = _axvline_styles(w.ax)
    assert any(abs(y) < 1e-9 and lw >= 1.5 for y, lw, _ in h), f"y=0 nicht dick: {h}"
    assert any(abs(x) < 1e-9 and lw >= 1.5 for x, lw, _, _ in v), f"x=0 nicht dick: {v}"


def test_normal_y0_gestrichelt():
    w = _make_normal()
    h = _axhline_styles(w.ax)
    assert any(abs(y) < 1e-9 and ls == "--" for y, _, ls in h), (
        f"y=0 nicht gestrichelt: {h}"
    )


def test_normal_nullstellen_blau_gestrichelt():
    w = _make_normal("x^3 - 3x")  # Nullstellen bei 0, +-sqrt(3)
    v = _axvline_styles(w.ax)
    blue_dashed = [(x, c) for x, lw, ls, c in v if ls == "--" and c == "#2196F3"]
    xs = sorted(round(x, 2) for x, _ in blue_dashed)
    assert len(blue_dashed) >= 3, f"zu wenige blaue gestrichelte Linien: {v}"
    # Nullstellen bei ca. -1.73, 0, 1.73
    assert any(abs(x - (-1.73)) < 0.05 for x in xs)
    assert any(abs(x - 1.73) < 0.05 for x in xs)


def test_normal_wendepunkte_blau_gepunktet():
    w = _make_normal("x^3 - 3x")  # Wendepunkt bei x=0
    v = _axvline_styles(w.ax)
    assert any(ls == ":" and c == "#2196F3" for _, _, ls, c in v), (
        f"kein blauer Wendepunkt: {v}"
    )


def test_powers_jedes_panel_kreuz_dick_und_y0_gestrichelt():
    w = _make_powers("x^3")
    assert len(w._axes) == 3
    for ax in w._axes:
        h = _axhline_styles(ax)
        v = _axvline_styles(ax)
        assert any(abs(y) < 1e-9 and lw >= 1.5 and ls == "--" for y, lw, ls in h), (
            f"Panel y=0: {h}"
        )
        assert any(abs(x) < 1e-9 and lw >= 1.5 for x, lw, _, _ in v), f"Panel x=0: {v}"


def test_powers_nullstellen_blau_gestrichelt_in_allen_panels():
    w = _make_powers("x^3 - 3x")
    for ax in w._axes:
        v = _axvline_styles(ax)
        blue_dashed = [x for x, lw, ls, c in v if ls == "--" and c == "#2196F3"]
        assert len(blue_dashed) >= 3, f"Panel ohne blaue Nullstellen-Linien: {v}"
