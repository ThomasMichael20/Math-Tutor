"""Funktionsplotter-Widget: Graph, 1. Ableitung, 1. Stammfunktion."""

from __future__ import annotations

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app.math.polynomial import (
    antiderivative,
    critical_points,
    derivative,
    evaluate,
    inflection_points,
    parse_term,
    roots,
    symmetry,
    tangent_line,
    to_string,
)
from app.state_store import get_state


class PlotterWidget(QWidget):
    """Tab 1: Funktionsplotter mit Live-Update."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._poly = None
        self._deriv = None
        self._anti = None
        self._setup_ui()
        self._connect_signals()
        self._load_state()

    def _load_state(self):
        """Stellt gespeicherte Plotter-Einstellungen wieder her."""
        st = get_state().load()["plotter"]
        self.input_edit.setText(st.get("term", "x^3 - 3x"))
        self.chk_func.setChecked(st.get("func", True))
        self.chk_deriv.setChecked(st.get("deriv", True))
        self.chk_anti.setChecked(st.get("anti", True))
        self.chk_roots.setChecked(st.get("roots", True))
        self.chk_extrem.setChecked(st.get("extrem", True))
        self.chk_infl.setChecked(st.get("infl", True))
        self.chk_tangent.setChecked(st.get("tangent", False))
        self.tangent_x.setText(str(st.get("tangent_x", "0")))
        self.tangent_x.setEnabled(self.chk_tangent.isChecked())
        self.chk_powers.setChecked(st.get("powers", False))
        zoom = int(st.get("zoom", 100))
        self.zoom_slider.setValue(zoom)  # loest _on_zoom_slider aus -> _zoom gesetzt

    def _save_state(self):
        """Speichert alle Plotter-Einstellungen."""
        get_state().update(
            "plotter",
            {
                "term": self.input_edit.text(),
                "func": self.chk_func.isChecked(),
                "deriv": self.chk_deriv.isChecked(),
                "anti": self.chk_anti.isChecked(),
                "roots": self.chk_roots.isChecked(),
                "extrem": self.chk_extrem.isChecked(),
                "infl": self.chk_infl.isChecked(),
                "tangent": self.chk_tangent.isChecked(),
                "tangent_x": self.tangent_x.text(),
                "powers": self.chk_powers.isChecked(),
                "zoom": self.zoom_slider.value(),
            },
        )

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

        # Zoom-Regler (STRG+Mausrad funktioniert zusaetzlich direkt auf dem Plot)
        opt_layout.addWidget(QLabel("Zoom:"))
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(50, 300)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(140)
        self.zoom_label = QLabel("100 %")
        opt_layout.addWidget(self.zoom_slider)
        opt_layout.addWidget(self.zoom_label)

        for w in (
            self.chk_func,
            self.chk_deriv,
            self.chk_anti,
            self.chk_roots,
            self.chk_extrem,
            self.chk_infl,
            self.chk_tangent,
            self.tangent_x,
            self.chk_powers,
        ):
            opt_layout.addWidget(w)
        opt_layout.addStretch()
        layout.addLayout(opt_layout)

        # Matplotlib-Canvas in ScrollArea (horizontal + vertikal scrollbar bei zu kleiner Form)
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        self._axes = [self.ax]  # Liste aller Achsen (1 oder n)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(
            False
        )  # Canvas behaelt feste Groesse, Scrollbars erscheinen bei Bedarf
        self.scroll.setWidget(self.canvas)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._zoom = 1.0  # Zoomfaktor (1.0 = 100 %)
        self._sync_canvas_size()
        layout.addWidget(self.scroll, 1)

        # Info-Label
        self.info_label = QLabel("")
        self.info_label.setWordWrap(True)
        layout.addWidget(self.info_label)

        self.setLayout(layout)

    def _sync_canvas_size(self):
        """Canvas-Groesse = Figure-Groesse in Pixeln (Figure traegt bereits den Zoom)."""
        w_in, h_in = self.fig.get_size_inches()
        dpi = self.fig.dpi
        self.canvas.setMinimumSize(int(w_in * dpi), int(h_in * dpi))
        self.canvas.resize(int(w_in * dpi), int(h_in * dpi))

    def _apply_zoom(self, factor: float):
        """Zoom um Faktor aendern (geclampt 0.5–3.0), Slider synchronisieren, neu zeichnen."""
        self._zoom = max(0.5, min(3.0, self._zoom * factor))
        pct = int(round(self._zoom * 100))
        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(pct)
        self.zoom_slider.blockSignals(False)
        self.zoom_label.setText(f"{pct} %")
        self._rebuild_axes()
        self._redraw()

    def wheelEvent(self, event: QWheelEvent):
        """STRG+Mausrad auf dem Widget zoomt; normales Mausrad scrollt die ScrollArea (Default)."""
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            self._apply_zoom(1.15 if delta > 0 else 1 / 1.15)
            event.accept()
        else:
            super().wheelEvent(event)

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
        self.zoom_slider.valueChanged.connect(self._on_zoom_slider)
        # Persistenz: jede Einstellungsaenderung sofort speichern
        for chk in (
            self.chk_func,
            self.chk_deriv,
            self.chk_anti,
            self.chk_roots,
            self.chk_extrem,
            self.chk_infl,
            self.chk_tangent,
            self.chk_powers,
        ):
            chk.toggled.connect(lambda _=False: self._save_state())
        self.tangent_x.textChanged.connect(lambda _=None: self._save_state())
        self.input_edit.textChanged.connect(lambda _=None: self._save_state())
        self.zoom_slider.valueChanged.connect(lambda _=None: self._save_state())

    @Slot(int)
    def _on_zoom_slider(self, pct: int):
        """Slider direkt: absoluter Zoom in Prozent."""
        self._zoom = max(0.5, min(3.0, pct / 100.0))
        self.zoom_label.setText(f"{pct} %")
        self._rebuild_axes()
        self._redraw()
        self._save_state()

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
            self._save_state()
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
            n = max(n, 1)
            # sharey: gemeinsame durchgaengige Y-Achse, eigene X-Achse pro Panel
            # Jedes Panel quadratisch: Basis 8in breit -> Hoehe 8in * n; Zoom skaliert beides
            z = getattr(self, "_zoom", 1.0)
            self.fig.set_size_inches(8 * z, 8 * n * z)
            self._axes = self.fig.subplots(n, 1, sharex=False, sharey=True)
            for ax in self._axes:
                ax.set_box_aspect(
                    1
                )  # Panel-Rahmen quadratisch (unabhaengig vom Datenbereich)
                ax.set_aspect(
                    "equal", adjustable="datalim"
                )  # 1 Einheit x = 1 Einheit y
            if n == 1:
                self._axes = [self._axes]
            self.ax = self._axes[0]
        else:
            z = getattr(self, "_zoom", 1.0)
            self.fig.set_size_inches(8 * z, 6 * z)
            self.ax = self.fig.add_subplot(111)
            self.ax.set_box_aspect(1)
            self.ax.set_aspect("equal", adjustable="datalim")
            self._axes = [self.ax]
        # Canvas an die Figure-Groesse koppeln, damit die ScrollArea scrollen kann
        self._sync_canvas_size()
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
        # Gleicher quadratischer Datenbereich in JEDEM Panel:
        # xlim == ylim -> 1 Einheit x = 1 Einheit y (proportional, unverzerrt)
        lim = 5.5
        # Bezüge: Nullstellen/Wendepunkte der Ausgangsfunktion (Panel 0 = höchste Potenz)
        root_xs = roots(self._poly) if self.chk_roots.isChecked() else []
        infl_xs = (
            [x for x, _ in inflection_points(self._poly)]
            if self.chk_infl.isChecked()
            else []
        )
        # Panel-Index 0 = oben = x^n ... letzter = unten = x^1
        for i, ax in enumerate(self._axes):
            k = n - i  # Exponent: oben n, unten 1
            ax.clear()
            ax.set_box_aspect(1)  # quadratisch bleiben nach clear()
            ax.set_aspect("equal", adjustable="datalim")
            ys = xs**k
            ax.plot(xs, ys, linewidth=2, color="#FFB800" if k == n else "#4FC3F7")
            # Koordinatenkreuz: dickere Achsenlinien; y=0 gestrichelt durch alle Panels
            ax.axhline(0, color="white", linestyle="--", linewidth=1.5, alpha=0.9)
            ax.axvline(0, color="white", linewidth=1.8, alpha=0.9)
            ax.grid(True, alpha=0.3)
            ax.set_title(f"y = x^{k}", fontsize=10)
            ax.set_xlabel("x (Einheit)")
            ax.set_ylabel("y (Einheit)")
            ax.set_xlim(-lim, lim)
            ax.set_ylim(-lim, lim)
            # Blaue gestrichelte Bezugslinien durch ALLE Panels (ausgehend von höchster Potenz)
            for r in root_xs:
                ax.axvline(r, color="#2196F3", linestyle="--", linewidth=1.2, alpha=0.8)
                ax.plot(r, r**k, "o", color="#2196F3", markersize=5)
            for xc in infl_xs:
                ax.axvline(xc, color="#2196F3", linestyle=":", linewidth=1.2, alpha=0.8)
                ax.plot(xc, xc**k, "s", color="#2196F3", markersize=5)
        # Gemeinsame Y-Achse: nur linkes Label sichtbar (sharey erledigt das)
        self.fig.suptitle(
            f"Potenzen von f(x) = {to_string(self._poly)} (Grad {n}) — x^{n} oben bis x^1 unten",
            fontsize=11,
        )
        try:
            self.fig.tight_layout(rect=(0, 0, 1, 0.96))
        except Exception:
            pass  # tight_layout kann bei box_aspect scheitern — Layout ohne Anpassung ist ok
        self.canvas.draw()

    def _redraw_normal(self):
        """Normal-Modus: alle Kurven in einer Achse (bisheriges Verhalten)."""
        if len(self._axes) != 1:
            self._rebuild_axes()
        ax = self.ax
        ax.clear()
        # Proportionale Darstellung: quadratischer Rahmen + aspect 'equal'
        # -> 1 Einheit auf der x-Achse = 1 Einheit auf der y-Achse (gleiche Pixel)
        ax.set_box_aspect(1)
        ax.set_aspect("equal", adjustable="datalim")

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
            ax.plot(
                xs,
                ys,
                label=f"f'(x) = {to_string(self._deriv)}",
                linewidth=1.5,
                linestyle="--",
            )

        if self.chk_anti.isChecked():
            ys = np.array([evaluate(self._anti, x) for x in xs])
            ax.plot(
                xs,
                ys,
                label=f"F(x) = {to_string(self._anti)} (C=0)",
                linewidth=1.5,
                linestyle=":",
            )

        # Markierungen
        if self.chk_roots.isChecked():
            for r in roots(self._poly):
                ax.axvline(
                    r, color="#2196F3", linestyle="--", linewidth=1.2, alpha=0.8
                )  # blau gestrichelt
                ax.plot(r, 0, "o", color="#2196F3", markersize=8)
                ax.annotate(
                    f"({r:.2f}|0)", (r, 0), textcoords="offset points", xytext=(5, 5)
                )

        if self.chk_extrem.isChecked():
            for xc, yc, art in critical_points(self._poly):
                color = "green" if art == "min" else "red"
                ax.plot(xc, yc, "o", color=color, markersize=8)
                ax.annotate(
                    f"{art} ({xc:.2f}|{yc:.2f})",
                    (xc, yc),
                    textcoords="offset points",
                    xytext=(5, 10),
                )

        if self.chk_infl.isChecked():
            for xc, yc in inflection_points(self._poly):
                ax.axvline(
                    xc, color="#2196F3", linestyle=":", linewidth=1.2, alpha=0.8
                )  # blau gepunktet
                ax.plot(xc, yc, "s", color="#2196F3", markersize=8)
                ax.annotate(
                    f"W ({xc:.2f}|{yc:.2f})",
                    (xc, yc),
                    textcoords="offset points",
                    xytext=(5, -15),
                )

        if self.chk_tangent.isChecked():
            try:
                x0 = float(self.tangent_x.text())
                m, b = tangent_line(self._poly, x0)
                ys_tangent = m * xs + b
                ax.plot(
                    xs, ys_tangent, "m-.", linewidth=1, label=f"Tangente bei x={x0}"
                )
                y0 = evaluate(self._poly, x0)
                ax.plot(x0, y0, "mo", markersize=8)
            except ValueError:
                pass

        # Koordinatenkreuz: dickere Achsenlinien; y=0 gestrichelt
        ax.axhline(0, color="black", linestyle="--", linewidth=1.5)
        ax.axvline(0, color="black", linewidth=1.8)
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)
        ax.set_xlabel("x (Einheit)")
        ax.set_ylabel("y (Einheit)")
        ax.set_title("Ganzrationale Funktion & Ableitungen")
        # Nach dem Zeichnen nochmal erzwingen (clear() setzt es sonst zurueck)
        ax.set_box_aspect(1)
        ax.set_aspect("equal", adjustable="datalim")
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
        sym_text = {
            "even": "achssymmetrisch (gerade)",
            "odd": "punktsymmetrisch zum Ursprung (ungerade)",
            "none": "keine Symmetrie",
        }[sym]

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
            parts.append(
                "Extrempunkte: "
                + ", ".join(f"{art} ({x:.3f}|{y:.3f})" for x, y, art in cp)
            )

        ip = inflection_points(self._poly)
        if ip:
            parts.append(
                "Wendepunkte: " + ", ".join(f"({x:.3f}|{y:.3f})" for x, y in ip)
            )

        self.info_label.setText("\n".join(parts))
