"""Chat-Widget (Tab 3): Freie Diskussion über Matheaufgaben mit OpenCode.

Modernes Chat-Design mit Bubbles (rechts = Du, links = KI-Lehrer).
"""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QThread, Signal, Slot, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QScrollArea,
)
from PySide6.QtGui import QFont

from app.tutor.opencode_client import ask, OpencodeError


_SYSTEM_PROMPT = (
    "ROLLE: Du bist ein freundlicher Mathe-Nachhilfelehrer für Schüler (Sekundarstufe). "
    "Antworte ausschließlich auf Deutsch. Erkläre Rechenwege Schritt für Schritt "
    "(nummerierte Schritte). Sei ermutigend. "
    "Nutze schlichte Schreibweise für Formeln (z. B. x^2, f'(x)). "
    "REGELN: Antworte NUR auf die Frage des Schülers. Stelle keine Rückfragen "
    "zu seiner Person, begrüße nicht mit einer Themenliste, sei direkt."
)


class _ChatWorker(QThread):
    """OpenCode-Aufruf im Hintergrund."""
    done = Signal(str)
    error = Signal(str)

    def __init__(self, history: list[dict], user_msg: str):
        super().__init__()
        self._history = history
        self._user_msg = user_msg

    def run(self):
        try:
            parts = [_SYSTEM_PROMPT]
            for turn in self._history:
                if turn["role"] == "user":
                    parts.append(f"Schüler: {turn['text']}")
                else:
                    parts.append(f"Lehrer: {turn['text']}")
            parts.append(f"Schüler: {self._user_msg}")
            parts.append("Lehrer:")
            prompt = "\n\n".join(parts)

            answer = ask(prompt)
            self.done.emit(answer)
        except OpencodeError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Unerwarteter Fehler: {e}")


class ChatWidget(QWidget):
    """Tab 3: Freier Chat mit KI-Lehrer (Bubbles)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._history: list[dict] = []  # {"role": "user"/"assistant", "text": "..."}
        self._worker: _ChatWorker | None = None
        self._thinking_label = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Chat-Bereich in ScrollArea
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: #1E1E2E; }")

        self.chat_container = QWidget()
        self.chat_container.setStyleSheet("background: #1E1E2E;")
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setContentsMargins(16, 16, 16, 16)
        self.chat_layout.setSpacing(8)
        self.chat_layout.addStretch()  # neuer Inhalt kommt vor dem Stretch

        self.scroll.setWidget(self.chat_container)
        layout.addWidget(self.scroll, 1)

        # Eingabe-Zeile
        inp_layout = QHBoxLayout()
        inp_layout.setContentsMargins(16, 8, 16, 16)
        inp_layout.setSpacing(8)

        self.txt_input = QLineEdit()
        self.txt_input.setPlaceholderText("Deine Frage (z. B. 'Wie berechne ich die Nullstellen von x^3 - 4x?')")
        self.txt_input.setMinimumHeight(40)
        self.txt_input.setFont(QFont("Segoe UI", 13))
        inp_layout.addWidget(self.txt_input, 1)

        self.btn_send = QPushButton("Senden")
        self.btn_send.setMinimumHeight(40)
        self.btn_send.setMinimumWidth(90)
        self.btn_send.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.btn_send.setProperty("primary", True)
        self.btn_send.style().unpolish(self.btn_send)
        self.btn_send.style().polish(self.btn_send)
        inp_layout.addWidget(self.btn_send)

        layout.addLayout(inp_layout)

        self.setLayout(layout)

        self.btn_send.clicked.connect(self._on_send)
        self.txt_input.returnPressed.connect(self._on_send)

        # Willkommens-Nachricht
        self._append_assistant(
            "Hallo! Ich bin dein KI-Mathe-Lehrer. Stell mir jede Frage zu "
            "Analysis, Geometrie oder Stochastik – ich erkläre dir den Rechenweg "
            "Schritt für Schritt. 🎓",
            is_welcome=True
        )

    @Slot()
    def _on_send(self):
        msg = self.txt_input.text().strip()
        if not msg:
            return

        self._append_user(msg)
        self.txt_input.clear()
        self.txt_input.setEnabled(False)
        self.btn_send.setEnabled(False)

        # "Tutor denkt nach..." anzeigen
        self._show_thinking()

        self._worker = _ChatWorker(self._history, msg)
        self._worker.done.connect(self._on_reply)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _show_thinking(self):
        """Zeigt 'Tutor denkt nach...' als temporäre Nachricht."""
        self._remove_thinking()
        self._thinking_label = QWidget()
        self._thinking_label.setStyleSheet("""
            QLabel {
                color: #808090;
                font-style: italic;
                padding: 6px 12px;
            }
        """)
        lay = QHBoxLayout(self._thinking_label)
        lay.setContentsMargins(40, 4, 40, 4)
        from PySide6.QtWidgets import QLabel
        lbl = QLabel("🤔 Tutor denkt nach …")
        lbl.setStyleSheet("color: #808090; font-style: italic;")
        lay.addWidget(lbl)
        lay.addStretch()
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, self._thinking_label)
        self._scroll_to_bottom()

    def _remove_thinking(self):
        if self._thinking_label:
            self._thinking_label.deleteLater()
            self._thinking_label = None

    def _append_user(self, text: str):
        self._history.append({"role": "user", "text": text})
        self._add_bubble(text, is_user=True)
        self._scroll_to_bottom()

    def _append_assistant(self, text: str, is_welcome: bool = False):
        if not is_welcome:
            self._history.append({"role": "assistant", "text": text})
        self._remove_thinking()
        self._add_bubble(text, is_user=False, is_welcome=is_welcome)
        self._scroll_to_bottom()

    def _add_bubble(self, text: str, is_user: bool, is_welcome: bool = False):
        """Fügt eine Chat-Bubble (HTML) in den Layout ein."""
        from PySide6.QtWidgets import QLabel
        bubble = QLabel()
        bubble.setWordWrap(True)
        bubble.setTextFormat(Qt.TextFormat.RichText)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        time_str = datetime.now().strftime("%H:%M")
        escaped = self._escape(text).replace("\n", "<br>")

        if is_user:
            bubble.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #FFB800, stop:1 #FFD000);
                    color: #1E1E2E;
                    border-radius: 18px 18px 4px 18px;
                    padding: 10px 14px;
                }
            """)
            bubble.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            html = (
                f'<div style="text-align: right;">'
                f'{escaped}'
                f'<br><span style="font-size: 10px; color: #404040;">{time_str}</span>'
                f'</div>'
            )
            # Container für Rechtsbündigkeit
            container = QWidget()
            cl = QHBoxLayout(container)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.addStretch()
            cl.addWidget(bubble)
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, container)
        else:
            bubble.setStyleSheet("""
                QLabel {
                    background: #2D2D3D;
                    color: #E8E8E8;
                    border: 1px solid #3A3A4A;
                    border-radius: 18px 18px 18px 4px;
                    padding: 10px 14px;
                }
            """)
            if is_welcome:
                html = (
                    f'<div style="color: #A0A0B0; font-size: 12px;">'
                    f'{escaped}'
                    f'</div>'
                )
            else:
                html = (
                    f'{escaped}'
                    f'<br><span style="font-size: 10px; color: #606070;">{time_str}</span>'
                )
            container = QWidget()
            cl = QHBoxLayout(container)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.addWidget(bubble)
            cl.addStretch()
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, container)

        bubble.setText(html)

    @Slot(str)
    def _on_reply(self, text: str):
        self._append_assistant(text)
        self.txt_input.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.txt_input.setFocus()

    @Slot(str)
    def _on_error(self, msg: str):
        self._append_assistant(f"⚠️ Fehler: {msg}")
        self.txt_input.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.txt_input.setFocus()

    def _scroll_to_bottom(self):
        # Scrollen muss nach Layout-Update geschehen
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        ))

    @staticmethod
    def _escape(s: str) -> str:
        return (
            s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
        )
