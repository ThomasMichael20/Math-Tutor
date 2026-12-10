"""Mathe_Tutor — Lernprogramm für Mathematik (NRW Sek II / Abitur).

Start: python main.py
Tabs: Funktionsplotter | Übungen (NRW-Abitur-Datenbank) | Chat (KI-Lehrer via OpenCode)
"""

from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget
from PySide6.QtGui import QFont

from app.gui.style import apply_stylesheet
from app.gui.plotter_widget import PlotterWidget
from app.gui.exercise_widget import ExerciseWidget
from app.gui.chat_widget import ChatWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mathe-Tutor — Analysis • Geometrie • Stochastik (NRW)")
        self.resize(1200, 800)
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

        # Plotter direkt mit Beispielfunktion zeichnen
        self.plotter._on_plot()

    def closeEvent(self, event):
        """Alle laufenden Hintergrund-Threads sauber beenden (keine Zombie-Prozesse)."""
        for w in (self.exercise, self.chat):
            worker = getattr(w, "_worker", None)
            if worker is not None and worker.isRunning():
                worker.requestInterruption()
                worker.wait(3000)
        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    apply_stylesheet(app)
    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
