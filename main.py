"""Mathe_Tutor — Lernprogramm für Mathematik (NRW Sek II / Abitur).

Start: python main.py
Tabs: Funktionsplotter | Übungen (NRW-Abitur-Datenbank) | Chat (KI-Lehrer via OpenCode)
"""

from __future__ import annotations

import logging
import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget

from app.gui.chat_widget import ChatWidget
from app.gui.exercise_widget import ExerciseWidget
from app.gui.plotter_widget import PlotterWidget
from app.gui.style import apply_stylesheet
from app.logging_setup import setup_logging
from app.state_store import get_state

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mathe-Tutor — Analysis • Geometrie • Stochastik (NRW)")
        st = get_state().load()["window"]
        self.resize(int(st.get("width", 1200)), int(st.get("height", 800)))
        self.setMinimumSize(800, 600)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
        self.setCentralWidget(self.tabs)

        self.plotter = PlotterWidget()
        self.exercise = ExerciseWidget()
        self.chat = ChatWidget()

        self.tabs.addTab(self.plotter, "📈  Funktionsplotter")
        self.tabs.addTab(self.exercise, "✏️  Übungen (NRW Abitur)")
        self.tabs.addTab(self.chat, "💬  KI-Chat")

        # Plotter direkt mit wiederhergestellter Funktion zeichnen
        self.plotter._on_plot()

        # Gespeicherten Tab wiederherstellen
        tab = int(st.get("tab", 0))
        if 0 <= tab < self.tabs.count():
            self.tabs.setCurrentIndex(tab)
        self.tabs.currentChanged.connect(self._on_tab_changed)

    def _on_tab_changed(self, idx: int):
        get_state().update("window", {"tab": idx})

    def closeEvent(self, event):
        """Fenstergeometrie speichern + laufende Hintergrund-Threads sauber beenden."""
        get_state().update(
            "window",
            {
                "width": self.width(),
                "height": self.height(),
                "tab": self.tabs.currentIndex(),
            },
        )
        for w in (self.exercise, self.chat):
            worker = getattr(w, "_worker", None)
            if worker is not None and worker.isRunning():
                worker.requestInterruption()
                worker.wait(3000)
        event.accept()


def main() -> int:
    log_file = setup_logging()
    logger.info("Mathe-Tutor startet, Logdatei: %s", log_file)
    app = QApplication(sys.argv)
    apply_stylesheet(app)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
