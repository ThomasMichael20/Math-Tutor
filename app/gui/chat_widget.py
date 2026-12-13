"""Chat-Widget (Tab 3): Freie Diskussion über Matheaufgaben mit OpenCode.

Modernes Chat-Design mit Bubbles (rechts = Du, links = KI-Lehrer).
Links: Liste aller Chats (Titel = erste Frage gekürzt). Rechts: Verlauf + Eingabe.
"""

from __future__ import annotations

import logging
from copy import deepcopy
from datetime import datetime
from uuid import uuid4

from PySide6.QtCore import Qt, QThread, QTimer, Signal, Slot
from PySide6.QtGui import QAction, QCursor, QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from app.state_store import get_state, load_seed_chats
from app.tutor.opencode_client import OpenCodeError, ask

logger = logging.getLogger(__name__)


_SYSTEM_PROMPT = (
    "ROLLE: Du bist ein freundlicher Mathe-Nachhilfelehrer für einen jungen Erwachsenen "
    "(ca. 18-25 Jahre, z. B. Azubi oder Studienanfänger). "
    "Antworte ausschließlich auf Deutsch. Erkläre Rechenwege Schritt für Schritt "
    "(nummerierte Schritte). Sei ermutigend. "
    "Nutze schlichte Schreibweise für Formeln (z. B. x^2, f'(x)). "
    "Jede Erklärung MUSS ein konkretes Rechenbeispiel enthalten (Zahlen einsetzen und "
    "rechnen, nicht nur Formel hinschreiben). "
    "Verknüpfe das Thema wenn möglich mit Alltag oder Wirtschaft, z. B. Handyvertrag: "
    "Grundgebuehr + Minutenpreis als Kostenfunktion K(m) = 9,99 EUR + m * 0,08 EUR "
    "modellieren und das Minimum/Extremum berechnen. "
    "REGELN: Antworte NUR auf die Frage des Schülers. Stelle keine Rückfragen "
    "zu seiner Person, begrüße nicht mit einer Themenliste, sei direkt."
)

# Quick-Fragen als Frage+Antwort-Paare — werden NICHT mehr als Buttons über der
# Eingabe angezeigt (vom User entfernt), bleiben aber als Daten/Beispiel erhalten.
QUICK_QUESTIONS = [
    {
        "question": "Wofür sind Extremwertaufgaben? Erklär es mir mit einem Alltagsbeispiel (z. B. günstiger Handyvertrag).",
        "demo_answer": (
            "Extremwertaufgaben fragt nach dem größten/kleinsten Wert einer Funktion – "
            "z. B. maximaler Gewinn oder minimale Kosten.\n\n"
            "Beispiel Handyvertrag: Dein Gewinn bei x verkauften Verträgen ist "
            "G(x) = -0,01x^2 + 3x - 50 (EUR).\n"
            "1) Ableiten: G'(x) = -0,02x + 3\n"
            "2) Nullsetzen: -0,02x + 3 = 0  ->  x = 150 Verträge\n"
            "3) Einsetzen: G(150) = -0,01*150^2 + 3*150 - 50 = -225 + 450 - 50 = 175 EUR\n"
            "4) Zweite Ableitung prüfen: G''(x) = -0,02 < 0 -> Maximum.\n\n"
            "Antwort: Bei 150 Verträgen ist der Gewinn mit 175 EUR am höchsten. "
            "So findest du in der Wirtschaft den optimalen Preis oder die optimale Menge."
        ),
    },
]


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

            answer, _sid = ask(prompt)
            self.done.emit(answer)
        except OpenCodeError as e:
            logger.error("OpenCode-Fehler im Chat: %s", e)
            self.error.emit(str(e))
        except Exception as e:
            logger.exception("Unerwarteter Fehler im Chat-Worker")
            self.error.emit(f"Unerwarteter Fehler: {e}")


class ChatWidget(QWidget):
    """Tab 3: Freier Chat mit KI-Lehrer (Bubbles) + linke Chat-Liste."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._chats: list[dict] = []  # [{"id", "title", "history": [...]}]
        self._active_chat_id: str | None = None
        self._worker: _ChatWorker | None = None
        self._thinking_label = None
        self._setup_ui()
        self._load_from_state()

    def _setup_ui(self):
        # Haupt-Layout: Splitter (links Liste, rechts Chat)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("QSplitter::handle { background: #3A3A4A; }")

        # --- LINKE SEITE: Chat-Liste ---
        left = QWidget()
        left.setMinimumWidth(220)
        left.setMaximumWidth(320)
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(8, 8, 8, 8)
        left_lay.setSpacing(8)

        # Header: "Chats" + "+ Neuer Chat"
        header_lay = QHBoxLayout()
        header_lay.setContentsMargins(0, 0, 0, 0)
        lbl_chats = QLabel("Chats")
        lbl_chats.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        lbl_chats.setStyleSheet("color: #E8E8E8;")
        header_lay.addWidget(lbl_chats)
        header_lay.addStretch()

        self.btn_new_chat = QPushButton("+ Neuer Chat")
        self.btn_new_chat.setMinimumHeight(28)
        self.btn_new_chat.setFont(QFont("Segoe UI", 9))
        self.btn_new_chat.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new_chat.clicked.connect(self._on_new_chat)
        header_lay.addWidget(self.btn_new_chat)

        left_lay.addLayout(header_lay)

        self.chat_list = QListWidget()
        self.chat_list.setAlternatingRowColors(True)
        self.chat_list.setStyleSheet("""
            QListWidget {
                background: #1E1E2E;
                border: 1px solid #3A3A4A;
                border-radius: 6px;
                font-size: 12px;
                outline: none;
            }
            QListWidget::item {
                padding: 8px 10px;
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background: #FFB800;
                color: #1E1E2E;
            }
            QListWidget::item:hover:!selected {
                background: #2A2A3A;
            }
        """)
        self.chat_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.chat_list.customContextMenuRequested.connect(self._show_chat_context_menu)
        self.chat_list.currentRowChanged.connect(self._on_list_selection)
        left_lay.addWidget(self.chat_list, 1)

        splitter.addWidget(left)

        # --- RECHTE SEITE: Chat-Verlauf + Eingabe ---
        right = QWidget()
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(0, 0, 0, 0)
        right_lay.setSpacing(0)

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
        right_lay.addWidget(self.scroll, 1)

        # Quick-Fragen-Buttons entfernt (vom User nicht gewünscht):
        # QUICK_QUESTIONS bleibt als Datenquelle erhalten, wird aber nicht angezeigt.
        self.quick_buttons: list[QPushButton] = []

        # Eingabe-Zeile
        inp_layout = QHBoxLayout()
        inp_layout.setContentsMargins(16, 8, 16, 16)
        inp_layout.setSpacing(8)

        self.txt_input = QLineEdit()
        self.txt_input.setPlaceholderText(
            "Deine Frage (z. B. 'Wie berechne ich die Nullstellen von x^3 - 4x?')"
        )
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

        right_lay.addLayout(inp_layout)

        splitter.addWidget(right)
        splitter.setSizes([260, 940])  # Start-Größen

        # Gesamtes Widget
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(splitter)

        self.btn_send.clicked.connect(self._on_send)
        self.txt_input.returnPressed.connect(self._on_send)

    # ---------- State laden / speichern ----------

    def _load_from_state(self):
        """Lädt Chats aus StateStore und baut die Liste auf."""
        state = get_state().load()
        chat_sec = state.get("chat", {})
        chats = chat_sec.get("chats", [])
        active = chat_sec.get("active_chat_id")

        # Falls State leer oder keine Chats -> Seed laden
        if not chats:
            seed = deepcopy(load_seed_chats())
            self._chats = seed
            self._active_chat_id = seed[0]["id"] if seed else None
            self._save_state()
        else:
            self._chats = chats
            # Falls aktiver Chat gelöscht wurde (Migration/Fehler): ersten nehmen
            if active not in {c["id"] for c in self._chats}:
                active = self._chats[0]["id"] if self._chats else None
            self._active_chat_id = active

        self._rebuild_list()
        if self._active_chat_id:
            self._select_chat(self._active_chat_id)
        else:
            self._show_welcome()

    def _save_state(self):
        """Speichert komplette Chat-Sektion (chats + active_chat_id)."""
        get_state().update(
            "chat",
            {
                "chats": self._chats,
                "active_chat_id": self._active_chat_id,
            },
        )

    def _save_active_history(self):
        """Speichert nur den Verlauf des aktiven Chats (nach jeder Nachricht)."""
        active = self._active_chat()
        if active:
            # State neu laden, chats updaten, speichern (atomar über update)
            state = get_state().load()
            state.setdefault("chat", {})["chats"] = self._chats
            state["chat"]["active_chat_id"] = self._active_chat_id
            get_state().save(state)

    def _rebuild_list(self):
        """Erstellt QListWidget-Einträge aus self._chats."""
        self.chat_list.blockSignals(True)
        self.chat_list.clear()
        for chat in self._chats:
            item = QListWidgetItem(chat["title"])
            item.setData(Qt.ItemDataRole.UserRole, chat["id"])
            # ToolTip zeigt erste User-Nachricht (ganz)
            for t in chat.get("history", []):
                if t.get("role") == "user":
                    item.setToolTip(t["text"])
                    break
            self.chat_list.addItem(item)
        self.chat_list.blockSignals(False)
        # Selektion auf aktiven Chat setzen
        if self._active_chat_id:
            for i in range(self.chat_list.count()):
                if (
                    self.chat_list.item(i).data(Qt.ItemDataRole.UserRole)
                    == self._active_chat_id
                ):
                    self.chat_list.setCurrentRow(i)
                    break

    # ---------- Chat-Operationen ----------

    def _active_chat(self) -> dict | None:
        if not self._active_chat_id:
            return None
        for c in self._chats:
            if c["id"] == self._active_chat_id:
                return c
        return None

    def _active_history(self) -> list[dict]:
        chat = self._active_chat()
        return chat["history"] if chat else []

    def _select_chat(self, chat_id: str):
        """Wechselt den aktiven Chat und baut den rechten Verlauf neu auf."""
        chat = next((c for c in self._chats if c["id"] == chat_id), None)
        if not chat:
            return
        self._active_chat_id = chat_id
        self._rebuild_chat_view()
        self._save_state()
        # Selektion in Liste (ohne Signal zu feuern)
        self.chat_list.blockSignals(True)
        for i in range(self.chat_list.count()):
            if self.chat_list.item(i).data(Qt.ItemDataRole.UserRole) == chat_id:
                self.chat_list.setCurrentRow(i)
                break
        self.chat_list.blockSignals(False)

    def _on_list_selection(self, row: int):
        """Klick in der Liste -> Chat wechseln."""
        if row < 0:
            return
        item = self.chat_list.item(row)
        chat_id = item.data(Qt.ItemDataRole.UserRole)
        if chat_id != self._active_chat_id:
            self._select_chat(chat_id)

    def _on_new_chat(self):
        """Legt einen neuen leeren Chat an (ans Ende) und macht ihn aktiv."""
        new_id = f"chat-{uuid4().hex[:8]}"
        new_chat = {
            "id": new_id,
            "title": "Neuer Chat",
            "history": [],
        }
        self._chats.append(new_chat)
        self._rebuild_list()
        self._select_chat(new_id)

    def _delete_chat(self, chat_id: str):
        """Löscht einen Chat. Wenn der letzte gelöscht wird -> neuer leerer Chat."""
        self._chats = [c for c in self._chats if c["id"] != chat_id]
        if not self._chats:
            self._on_new_chat()
        else:
            if self._active_chat_id == chat_id:
                self._select_chat(self._chats[0]["id"])
            self._rebuild_list()
        self._save_state()

    def _show_chat_context_menu(self, pos):
        """Rechtsklick in Liste -> Löschen."""
        item = self.chat_list.itemAt(pos)
        if not item:
            return
        chat_id = item.data(Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        act_delete = QAction("🗑  Chat löschen", self)
        act_delete.triggered.connect(lambda: self._confirm_delete(chat_id))
        menu.addAction(act_delete)
        menu.exec(QCursor.pos())

    def _confirm_delete(self, chat_id: str):
        if len(self._chats) <= 1:
            # letzter Chat nicht löschbar ohne Ersatz — _delete_chat macht das schon
            pass
        if (
            QMessageBox.question(
                self,
                "Chat löschen",
                "Diesen Chat wirklich löschen? Der Vorgang kann nicht rückgängig gemacht werden.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            == QMessageBox.StandardButton.Yes
        ):
            self._delete_chat(chat_id)

    # ---------- Chat-Ansicht (rechts) ----------

    def _rebuild_chat_view(self):
        """Baut den rechten Chat-Verlauf aus dem aktiven Chat neu auf."""
        # Alte Widgets entfernen
        while self.chat_layout.count() > 1:  # Stretch am Ende behalten
            w = self.chat_layout.takeAt(0).widget()
            if w:
                w.deleteLater()

        history = self._active_history()
        if not history:
            self._show_welcome()
            return

        for turn in history:
            self._add_bubble(turn["text"], is_user=(turn["role"] == "user"))
        self._scroll_to_bottom()

    def _show_welcome(self):
        """Zeigt Willkommens-Nachricht im leeren Chat."""
        self._append_assistant(
            "Hallo! Ich bin dein KI-Mathe-Lehrer. Stell mir jede Frage zu "
            "Analysis, Geometrie oder Stochastik – ich erkläre dir den Rechenweg "
            "Schritt für Schritt. 🎓",
            is_welcome=True,
        )

    def _add_bubble(self, text: str, is_user: bool, is_welcome: bool = False):
        """Fügt eine Chat-Bubble (HTML) in den Layout ein."""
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
            bubble.setAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            html = (
                f'<div style="text-align: right;">'
                f"{escaped}"
                f'<br><span style="font-size: 10px; color: #404040;">{time_str}</span>'
                f"</div>"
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
                html = f'<div style="color: #A0A0B0; font-size: 12px;">{escaped}</div>'
            else:
                html = (
                    f"{escaped}"
                    f'<br><span style="font-size: 10px; color: #606070;">{time_str}</span>'
                )
            container = QWidget()
            cl = QHBoxLayout(container)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.addWidget(bubble)
            cl.addStretch()
            self.chat_layout.insertWidget(self.chat_layout.count() - 1, container)

        bubble.setText(html)

    # ---------- Nachrichten senden / empfangen ----------

    def _on_send(self):
        msg = self.txt_input.text().strip()
        if not msg:
            return
        self._send(msg)

    def _send(self, msg: str):
        self._append_user(msg)
        self.txt_input.clear()
        self.txt_input.setEnabled(False)
        self.btn_send.setEnabled(False)

        self._show_thinking()
        self._start_worker(msg)

    def _start_worker(self, msg: str):
        self._worker = _ChatWorker(self._active_history(), msg)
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
        lbl = QLabel("🤔 Tutor denkt nach …")
        lbl.setStyleSheet("color: #808090; font-style: italic;")
        lay.addWidget(lbl)
        lay.addStretch()
        self.chat_layout.insertWidget(
            self.chat_layout.count() - 1, self._thinking_label
        )
        self._scroll_to_bottom()

    def _remove_thinking(self):
        if self._thinking_label:
            self._thinking_label.deleteLater()
            self._thinking_label = None

    def _append_user(self, text: str):
        # In History eintragen
        active = self._active_chat()
        if active:
            active["history"].append({"role": "user", "text": text})
            # Titel updaten, falls erster Eintrag
            if len(active["history"]) == 1:
                active["title"] = text[:40] + ("…" if len(text) > 40 else "")
                self._rebuild_list()
        self._add_bubble(text, is_user=True)
        self._scroll_to_bottom()
        self._save_active_history()

    def _append_assistant(self, text: str, is_welcome: bool = False):
        active = self._active_chat()
        if not is_welcome and active:
            active["history"].append({"role": "assistant", "text": text})
        self._remove_thinking()
        self._add_bubble(text, is_user=False, is_welcome=is_welcome)
        self._scroll_to_bottom()
        if not is_welcome:
            self._save_active_history()

    @Slot(str)
    def _on_reply(self, text: str):
        self._append_assistant(text)
        self.txt_input.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.txt_input.setFocus()

    @Slot(str)
    def _on_error(self, msg: str):
        logger.error("Chat-Fehler angezeigt: %s", msg)
        self._append_assistant(f"⚠️ Fehler: {msg}")
        self.txt_input.setEnabled(True)
        self.btn_send.setEnabled(True)
        self.txt_input.setFocus()

    def _scroll_to_bottom(self):
        # Scrollen muss nach Layout-Update geschehen
        QTimer.singleShot(
            0,
            lambda: self.scroll.verticalScrollBar().setValue(
                self.scroll.verticalScrollBar().maximum()
            ),
        )

    @staticmethod
    def _escape(s: str) -> str:
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
