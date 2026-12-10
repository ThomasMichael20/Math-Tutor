"""Zentrale QSS-Stylesheet für Mathe-Tutor.

Modernes, dunkles Design mit Akzentfarbe. Chat-Bubbles, Karten-Layouts,
lesbare Typografie.
"""

from __future__ import annotations

STYLESHEET = """
/* ===== BASIS ===== */
QWidget {
    font-family: "Segoe UI", "Ubuntu", "DejaVu Sans", sans-serif;
    font-size: 13px;
    color: #E8E8E8;
    background-color: #1E1E2E;
}

QMainWindow {
    background-color: #1E1E2E;
}

/* ===== SCROLLBARS ===== */
QScrollBar:vertical {
    background: #282838;
    width: 10px;
    border: none;
    border-radius: 5px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #5A5A7A;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #7A7A9A;
}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

/* ===== TABS ===== */
QTabWidget::pane {
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    background: #1E1E2E;
    margin-top: -1px;
}
QTabBar::tab {
    background: #282838;
    border: 1px solid #3A3A4A;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 10px 20px;
    margin-right: 2px;
    color: #A0A0B0;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #1E1E2E;
    border-color: #3A3A4A;
    color: #FFB800;
    border-bottom: 1px solid #1E1E2E;
}
QTabBar::tab:hover:!selected {
    background: #303040;
    color: #D0D0E0;
}

/* ===== BUTTONS ===== */
QPushButton {
    background-color: #2D2D3D;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    padding: 8px 16px;
    color: #E8E8E8;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #3A3A4A;
    border-color: #4A4A5A;
}
QPushButton:pressed {
    background-color: #252535;
}
QPushButton:disabled {
    background-color: #1E1E2E;
    border-color: #2A2A3A;
    color: #606070;
}

/* Primary Button (Akzent) */
QPushButton[primary="true"] {
    background-color: #FFB800;
    border-color: #FFB800;
    color: #1E1E2E;
    font-weight: 600;
}
QPushButton[primary="true"]:hover {
    background-color: #FFC800;
    border-color: #FFC800;
}
QPushButton[primary="true"]:pressed {
    background-color: #E6A800;
}
QPushButton[primary="true"]:disabled {
    background-color: #4A4A5A;
    border-color: #4A4A5A;
    color: #808090;
}

/* Danger Button */
QPushButton[danger="true"] {
    background-color: #C0392B;
    border-color: #C0392B;
    color: white;
}
QPushButton[danger="true"]:hover {
    background-color: #E74C3C;
}

/* ===== INPUTS ===== */
QLineEdit, QTextEdit {
    background-color: #282838;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    padding: 8px 12px;
    color: #E8E8E8;
    selection-background-color: #FFB800;
    selection-color: #1E1E2E;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #FFB800;
}
QLineEdit::placeholder {
    color: #606070;
}
QTextEdit {
    padding: 10px;
}

/* ===== COMBOBOX ===== */
QComboBox {
    background-color: #282838;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    padding: 6px 12px;
    color: #E8E8E8;
    min-height: 24px;
}
QComboBox:hover {
    border-color: #4A4A5A;
}
QComboBox:focus {
    border-color: #FFB800;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #A0A0B0;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background-color: #282838;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    selection-background-color: #FFB800;
    selection-color: #1E1E2E;
    color: #E8E8E8;
    outline: none;
}
QComboBox QAbstractItemView::item {
    padding: 8px 12px;
}
QComboBox QAbstractItemView::item:hover {
    background-color: #3A3A4A;
}

/* ===== LABELS ===== */
QLabel {
    color: #E8E8E8;
}
QLabel[heading="true"] {
    font-size: 16px;
    font-weight: 600;
    color: #FFB800;
}
QLabel[muted="true"] {
    color: #808090;
    font-size: 12px;
}
QLabel[success="true"] {
    color: #27AE60;
}
QLabel[error="true"] {
    color: #E74C3C;
}
QLabel[warning="true"] {
    color: #F39C12;
}

/* ===== GROUP BOX (für Karten) ===== */
QGroupBox {
    background-color: #252535;
    border: 1px solid #3A3A4A;
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 16px;
    font-weight: 600;
    color: #FFB800;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    left: 10px;
}

/* ===== PROGRESS BAR ===== */
QProgressBar {
    background-color: #282838;
    border: 1px solid #3A3A4A;
    border-radius: 6px;
    text-align: center;
    color: #E8E8E8;
    font-weight: 500;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FFB800, stop:1 #FFD000);
    border-radius: 5px;
}

/* ===== CHAT BUBBLES (via QTextEdit HTML) ===== */
/* User bubble (rechts) */
.chat-bubble-user {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #FFB800, stop:1 #FFD000);
    color: #1E1E2E;
    border-radius: 18px 18px 4px 18px;
    padding: 10px 14px;
    margin: 6px 40px 6px 60px;
    max-width: 70%;
    float: right;
    clear: both;
    font-weight: 500;
}
.chat-bubble-user-time {
    font-size: 10px;
    color: #404040;
    margin-top: 4px;
    text-align: right;
}

/* Assistant bubble (links) */
.chat-bubble-assistant {
    background: #2D2D3D;
    color: #E8E8E8;
    border: 1px solid #3A3A4A;
    border-radius: 18px 18px 18px 4px;
    padding: 10px 14px;
    margin: 6px 60px 6px 40px;
    max-width: 70%;
    float: left;
    clear: both;
}
.chat-bubble-assistant-time {
    font-size: 10px;
    color: #606070;
    margin-top: 4px;
    text-align: left;
}

/* Thinking indicator */
.chat-thinking {
    color: #808090;
    font-style: italic;
    padding: 6px 12px;
    margin: 4px 60px 4px 40px;
}

/* ===== EXERCISE CARD ===== */
.exercise-card {
    background: #252535;
    border: 1px solid #3A3A4A;
    border-radius: 10px;
    padding: 16px;
}
.exercise-card-header {
    color: #FFB800;
    font-weight: 600;
    font-size: 14px;
    margin-bottom: 8px;
}
.exercise-card-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 11px;
    font-weight: 600;
    margin-right: 6px;
}
.badge-easy { background: #27AE60; color: white; }
.badge-medium { background: #F39C12; color: #1E1E2E; }
.badge-hard { background: #C0392B; color: white; }
.badge-ef { background: #3498DB; color: white; }
.badge-qp { background: #9B59B6; color: white; }
.badge-lk { background: #E74C3C; color: white; }

/* ===== MESSAGE BOX ===== */
QMessageBox {
    background-color: #1E1E2E;
}
QMessageBox QLabel {
    color: #E8E8E8;
}
QMessageBox QPushButton {
    min-width: 80px;
}
"""


def apply_stylesheet(app) -> None:
    """Wendet das Stylesheet auf die QApplication an."""
    app.setStyleSheet(STYLESHEET)


def make_primary(btn) -> None:
    btn.setProperty("primary", True)
    btn.style().unpolish(btn)
    btn.style().polish(btn)


def make_danger(btn) -> None:
    btn.setProperty("danger", True)
    btn.style().unpolish(btn)
    btn.style().polish(btn)


def set_heading(label) -> None:
    label.setProperty("heading", True)
    label.style().unpolish(label)
    label.style().polish(label)


def set_muted(label) -> None:
    label.setProperty("muted", True)
    label.style().unpolish(label)
    label.style().polish(label)