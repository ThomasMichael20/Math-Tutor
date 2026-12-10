"""Funktionsplotter-Widget: Graph, 1. Ableitung, 1. Stammfunktion."""

from __future__ import annotations

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel,
    QCheckBox, QPushButton, QMessageBox,
)

from app.math.polynomial import (
    parse_term, evaluate, derivative, antiderivative, to_string,
    roots, critical_points, inflection_points, symmetry, tangent_line,
)


class PlotterWidget(QWidget):
    """Tab 1: Funktionsplotter mit Live-Update."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._poly = None
        self._deriv = None
        self._anti = None
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # Eingabezeile
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("f(x) ="))
        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText("z. B. 2x^3 - x + 4")
        self.input_edit.setText("x^3 - 3x")
        input_layout.addWidget(self.input_edit)

        self.btn_plot = QPushButton("Zeichnen")
        input_layout.addWidget(self.btn_plot)
        layout.addLayout(input_layout)

        # Optionen
        opt_layout = QHBoxLayout()
        self.chk_func = QCheckBox("f(x)")
        self.chk_func.setChecked(True)
        self.chk_deriv = QCheckBox("f'(x)")
        self.chk_deriv.setChecked(True)
        self.chk_anti = QCheckBox("Stammfunktion (C=0)")
        self.chk_anti.setChecked(True)
        self.chk_roots = QCheckBox("Nullstellen")
        self.chk_roots.setChecked(True)
        self.chk_extrem = QCheckBox("Extrempunkte")
        self.chk_extrem.setChecked(True)
        self.chk_infl = QCheckBox("Wendepunkte")
        self.chk_infl.setChecked(True)
        self.chk_tangent = QCheckBox("Tangente bei x =")
        self.tangent_x = QLineEdit("0")
        self.tangent_x.setFixedWidth(50)
        self.tangent_x.setEnabled(False)
        self.chk_powers = QCheckBox("Potenzen untereinander (x^1 … x^n)")

        for w in (self.chk_func, self.chk_deriv, self.chk_anti,
                  self.chk_roots, self.chk_extrem, self.chk_infl,
                  self.chk_tangent, self.tangent_x, self.chk_powers):
            opt_layout.addWidget(w)
        opt_layout.addStretch()
        layout.addLayout(opt_layout)

        # Matplotlib-Canvas
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        self._axes = [self.ax]  # Liste aller Achsen (1 oder n)
        layout.addWidget(self.canvas)

        # Info-Label
        self.info_label = QLabel("")
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)

        self.setLayout(layout)

    def _connect_signals(self):
        self.btn_plot.clicked.connect(self._on_plot)
        self.input_edit.returnPressed.connect(self._on_plot)
        self.chk_func.toggled.connect(self._redraw)
        self.chk_deriv.toggled.connect(self._redraw)
        self.chk_anti.toggled.connect(self._redraw)
        self.chk_roots.toggled.connect(self._redraw)
        self.chk_extrem.toggled.connect(self._redraw)
        self.chk_infl.toggled.connect(self._redraw)
        self.chk_tangent.toggled.connect(self._on_tangent_toggle)
        self.tangent_x.textChanged.connect(self._redraw)
        self.chk_powers.toggled.connect(self._on_powers_toggle)

    @Slot(bool)
    def _on_powers_toggle(self, checked: bool):
        """Wechselt zwischen einer Achse (alle Kurven) und n gestapelten Achsen (Potenzen)."""
        self._rebuild_axes()
        self._redraw()

    @Slot()
    def _on_plot(self):
        term = self.input_edit.text().strip()
        if not term:
            return
        try:
            self._poly = parse_term(term)
            self._deriv = derivative(self._poly)
            self._anti = antiderivative(self._poly)
            self._update_info()
            # Bei Grad-Aenderung im Potenzen-Modus Achsen neu aufbauen
            if self.chk_powers.isChecked():
                self._rebuild_axes()
            self._redraw()
        except Exception as e:
            QMessageBox.warning(self, "Fehler", f"Ungültiger Term:\n{e}")

    @Slot()
    def _on_tangent_toggle(self, checked: bool):
        self.tangent_x.setEnabled(checked)
        self._redraw()

    def _rebuild_axes(self):
        """Baut die Figure neu: 1 Achse (normal) oder n gestapelte Achsen (Potenzen-Modus)."""
        self.fig.clear()
        if self.chk_powers.isChecked() and self._poly is not None:
            n = self._poly.degree()
            if n < 1:
                n = 1
            # sharey: gemeinsame durchgaengige Y-Achse, eigene X-Achse pro Panel
            self.fig.set_size_inches(8, max(2.2 * n, 6))
            self._axes = self.fig.subplots(n, 1, sharex=False, sharey=True)
            if n == 1:
                self._axes = [self._axes]
            self.ax = self._axes[0]
        else:
            self.ax = self.fig.add_subplot(111)
            self._axes = [self.ax]
        self.canvas.draw()

    def _redraw(self):
        if self._poly is None:
            return

        if self.chk_powers.isChecked():
            self._redraw_powers()
        else:
            self._redraw_normal()

    def _redraw_powers(self):
        """Potenzen-Modus: x^n oben bis x^1 unten, gemeinsame Y-Achse, eigene X-Achse pro Panel."""
        n = max(self._poly.degree(), 1)
        if len(self._axes) != n:
            self._rebuild_axes()

        xs = np.linspace(-5, 5, 400)
        # Panel-Index 0 = oben = x^n ... letzter = unten = x^1
        for i, ax in enumerate(self._axes):
            k = n - i  # Exponent: oben n, unten 1
            ax.clear()
            ys = xs ** k
            ax.plot(xs, ys, linewidth=2, color='#FFB800' if k == n else '#4FC3F7')
            ax.axhline(0, color='white', linewidth=0.5, alpha=0.6)
            ax.axvline(0, color='white', linewidth=0.5, alpha=0.6)
            ax.grid(True, alpha=0.3)
            ax.set_title(f"y = x^{k}", fontsize=10)
            ax.set_xlabel('x')
            if i == 0:
                ax.set_ylabel('y (gemeinsam)')
        # Gemeinsame Y-Achse: nur linkes Label sichtbar (sharey erledigt das)
        self.fig.suptitle(f"Potenzen von f(x) = {to_string(self._poly)} (Grad {n}) — x^{n} oben bis x^1 unten",
                          fontsize=11)
        self.fig.tight_layout(rect=(0, 0, 1, 0.96))
        self.canvas.draw()

    def _redraw_normal(self):
        """Normal-Modus: alle Kurven in einer Achse (bisheriges Verhalten)."""
        if len(self._axes) != 1:
            self._rebuild_axes()
        ax = self.ax
        ax.clear()

        # x-Bereich bestimmen
        xs = self._compute_x_range()
        if len(xs) < 2:
            return

        # Funktionen zeichnen
        if self.chk_func.isChecked():
            ys = np.array([evaluate(self._poly, x) for x in xs])
            ax.plot(xs, ys, label=f"f(x) = {to_string(self._poly)}", linewidth=2)

        if self.chk_deriv.isChecked():
            ys = np.array([evaluate(self._deriv, x) for x in xs])
            ax.plot(xs, ys, label=f"f'(x) = {to_string(self._deriv)}", linewidth=1.5, linestyle='--')

        if self.chk_anti.isChecked():
            ys = np.array([evaluate(self._anti, x) for x in xs])
            ax.plot(xs, ys, label=f"F(x) = {to_string(self._anti)} (C=0)", linewidth=1.5, linestyle=':')

        # Markierungen
        if self.chk_roots.isChecked():
            for r in roots(self._poly):
                ax.plot(r, 0, 'ro', markersize=8)
                ax.annotate(f"({r:.2f}|0)", (r, 0), textcoords="offset points", xytext=(5, 5))

        if self.chk_extrem.isChecked():
            for xc, yc, art in critical_points(self._poly):
                color = 'green' if art == 'min' else 'red'
                ax.plot(xc, yc, 'o', color=color, markersize=8)
                ax.annotate(f"{art} ({xc:.2f}|{yc:.2f})", (xc, yc), textcoords="offset points", xytext=(5, 10))

        if self.chk_infl.isChecked():
            for xc, yc in inflection_points(self._poly):
                ax.plot(xc, yc, 'bs', markersize=8)
                ax.annotate(f"W ({xc:.2f}|{yc:.2f})", (xc, yc), textcoords="offset points", xytext=(5, -15))

        if self.chk_tangent.isChecked():
            try:
                x0 = float(self.tangent_x.text())
                m, b = tangent_line(self._poly, x0)
                ys_tangent = m * xs + b
                ax.plot(xs, ys_tangent, 'm-.', linewidth=1, label=f"Tangente bei x={x0}")
                y0 = evaluate(self._poly, x0)
                ax.plot(x0, y0, 'mo', markersize=8)
            except ValueError:
                pass

        ax.axhline(0, color='black', linewidth=0.5)
        ax.axvline(0, color='black', linewidth=0.5)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper left', fontsize=8)
        ax.set_xlabel('x')
        ax.set_ylabel('y')
        ax.set_title('Ganzrationale Funktion & Ableitungen')
        self.canvas.draw()

    def _compute_x_range(self) -> np.ndarray:
        """Sinnvoller x-Bereich basierend auf Nullstellen/Extrempunkten/Wendepunkten."""
        points = [0.0]
        points.extend(roots(self._poly))
        points.extend([x for x, _, _ in critical_points(self._poly)])
        points.extend([x for x, _ in inflection_points(self._poly)])

        if points:
            xmin, xmax = min(points), max(points)
            span = max(xmax - xmin, 4.0)
            xmin -= span * 0.3
            xmax += span * 0.3
        else:
            xmin, xmax = -5.0, 5.0

        return np.linspace(xmin, xmax, 400)

    def _update_info(self):
        """Info-Text unter dem Plot."""
        if self._poly is None:
            self.info_label.setText("")
            return

        sym = symmetry(self._poly)
        sym_text = {"even": "achssymmetrisch (gerade)", "odd": "punktsymmetrisch zum Ursprung (ungerade)",
                    "none": "keine Symmetrie"}[sym]

        parts = [
            f"f(x) = {to_string(self._poly)}",
            f"f'(x) = {to_string(self._deriv)}",
            f"F(x) = {to_string(self._anti)} (C=0)",
            f"Symmetrie: {sym_text}",
        ]

        r = roots(self._poly)
        if r:
            parts.append("Nullstellen: " + ", ".join(f"{v:.3f}" for v in r))

        cp = critical_points(self._poly)
        if cp:
            parts.append("Extrempunkte: " + ", ".join(f"{art} ({x:.3f}|{y:.3f})" for x, y, art in cp))

        ip = inflection_points(self._poly)
        if ip:
            parts.append("Wendepunkte: " + ", ".join(f"({x:.3f}|{y:.3f})" for x, y in ip))

        self.info_label.setText("\n".join(parts))
