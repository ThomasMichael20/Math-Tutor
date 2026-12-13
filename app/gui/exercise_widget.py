"""Übungs-Widget (Tab 2): NRW-Abitur-Aufgaben mit KI-Feedback.

Zweispalten-Layout:
- Links: Inhaltsfelder (A/G/S) mit Themen-Baum, Schwierigkeits-Filter, Fortschritt
- Rechts: Aufgabenkarte mit Frage, Eingabe, Prüfen, Musterlösung
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.gui.style import make_primary
from app.state_store import get_state
from app.tutor.exercise import Exercise
from app.tutor.exercise_db import DBExercise, get_db
from app.tutor.tutor import Feedback, get_tutor


class _Worker(QThread):
    """Führt OpenCode-Aufruf im Hintergrund aus (UI bleibt responsiv)."""

    done = Signal(Feedback)
    error = Signal(str)

    def __init__(self, tutor, exercise: Exercise, user_answer: str):
        super().__init__()
        self._tutor = tutor
        self._exercise = exercise
        self._answer = user_answer

    def run(self):
        try:
            fb = self._tutor.check(self._exercise, self._answer)
            self.done.emit(fb)
        except Exception as e:
            self.error.emit(str(e))


def _db_to_exercise(db_ex: DBExercise) -> Exercise:
    """Konvertiert DBExercise in das alte Exercise-Format für Tutor-Kompatibilität."""
    return Exercise(
        thema=db_ex.thema,
        funktion=db_ex.funktion,
        frage=db_ex.frage,
        expected=db_ex.expected,
        loesungsweg=db_ex.loesungsweg,
    )


class ExerciseCard(QFrame):
    """Eine einzelne Aufgabenkarte (rechts im Splitter)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("exerciseCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            #exerciseCard {
                background: #252535;
                border: 1px solid #3A3A4A;
                border-radius: 10px;
            }
        """)
        self._current_db_ex: DBExercise | None = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Header: Thema + Badges
        header_layout = QHBoxLayout()
        self.lbl_thema = QLabel("Keine Aufgabe gewählt")
        self.lbl_thema.setProperty("heading", True)
        self.lbl_thema.setWordWrap(True)
        header_layout.addWidget(self.lbl_thema, 1)

        self.lbl_difficulty = QLabel()
        self.lbl_difficulty.setStyleSheet("""
            QLabel { padding: 2px 10px; border-radius: 10px; font-size: 11px; font-weight: 600; }
        """)
        header_layout.addWidget(self.lbl_difficulty)
        layout.addLayout(header_layout)

        # Stufen-Badges
        self.stage_layout = QHBoxLayout()
        self.stage_layout.setSpacing(6)
        layout.addLayout(self.stage_layout)

        # Frage
        self.lbl_question = QLabel()
        self.lbl_question.setWordWrap(True)
        self.lbl_question.setFont(QFont("Segoe UI", 13))
        self.lbl_question.setStyleSheet("color: #E8E8E8; line-height: 1.5;")
        layout.addWidget(self.lbl_question)

        # Funktion (falls vorhanden)
        self.lbl_funktion = QLabel()
        self.lbl_funktion.setFont(QFont("Consolas", 12))
        self.lbl_funktion.setStyleSheet(
            "color: #FFB800; background: #1E1E2E; padding: 8px; border-radius: 6px;"
        )
        self.lbl_funktion.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(self.lbl_funktion)

        # Antwort-Eingabe
        ans_layout = QHBoxLayout()
        ans_layout.setSpacing(10)
        self.txt_answer = QLineEdit()
        self.txt_answer.setPlaceholderText(
            "Deine Antwort (z. B. (-2|0), (0|0), (2|0) oder 3x^2 - 2x)"
        )
        self.txt_answer.setMinimumHeight(44)
        self.txt_answer.setFont(QFont("Segoe UI", 13))
        self.txt_answer.returnPressed.connect(self._on_submit_clicked)
        ans_layout.addWidget(self.txt_answer, 1)

        self.btn_submit = QPushButton("Antwort prüfen")
        self.btn_submit.setMinimumHeight(44)
        self.btn_submit.setMinimumWidth(140)
        self.btn_submit.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        make_primary(self.btn_submit)
        self.btn_submit.clicked.connect(self._on_submit_clicked)
        ans_layout.addWidget(self.btn_submit)
        layout.addLayout(ans_layout)

        # Fortschrittsanzeige (wird vom Parent gesetzt)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Fortschritt: %p%")
        self.progress_bar.setFixedHeight(24)
        layout.addWidget(self.progress_bar)

        # Feedback-Bereich
        self.txt_feedback = QTextEdit()
        self.txt_feedback.setReadOnly(True)
        self.txt_feedback.setFont(QFont("Consolas", 11))
        self.txt_feedback.setStyleSheet("""
            QTextEdit {
                background: #1E1E2E;
                border: 1px solid #3A3A4A;
                border-radius: 6px;
                padding: 12px;
                color: #E8E8E8;
            }
        """)
        self.txt_feedback.setMinimumHeight(120)
        layout.addWidget(self.txt_feedback, 1)

        # Musterlösung (aufklappbar)
        self.btn_solution = QPushButton("Musterlösung anzeigen")
        self.btn_solution.setCheckable(True)
        self.btn_solution.setFont(QFont("Segoe UI", 11))
        self.btn_solution.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #3A3A4A;
                border-radius: 6px;
                padding: 8px 12px;
                color: #A0A0B0;
            }
            QPushButton:hover {
                background: #303040;
                color: #FFB800;
                border-color: #FFB800;
            }
            QPushButton:checked {
                background: #303040;
                color: #FFB800;
                border-color: #FFB800;
            }
        """)
        self.btn_solution.toggled.connect(self._on_toggle_solution)
        layout.addWidget(self.btn_solution)

        self.lbl_solution = QLabel()
        self.lbl_solution.setWordWrap(True)
        self.lbl_solution.setFont(QFont("Consolas", 11))
        self.lbl_solution.setStyleSheet(
            "color: #A0A0B0; background: #1E1E2E; padding: 12px; border-radius: 6px; border: 1px solid #3A3A4A;"
        )
        self.lbl_solution.setVisible(False)
        layout.addWidget(self.lbl_solution)

        # Nächste Aufgabe
        self.btn_next = QPushButton("Nächste Aufgabe")
        self.btn_next.setMinimumHeight(40)
        self.btn_next.setFont(QFont("Segoe UI", 12, QFont.Weight.Medium))
        self.btn_next.clicked.connect(self._on_next_clicked)
        layout.addWidget(self.btn_next)

        self.setLayout(layout)

        # Callbacks (werden vom Parent gesetzt)
        self.on_submit = None
        self.on_next = None

    def set_exercise(self, db_ex: DBExercise):
        self._current_db_ex = db_ex
        self.lbl_thema.setText(db_ex.thema)

        # Schwierigkeit Badge
        diff = db_ex.schwierigkeit
        colors = {
            "leicht": ("#27AE60", "white"),
            "mittel": ("#F39C12", "#1E1E2E"),
            "schwer": ("#C0392B", "white"),
        }
        bg, fg = colors.get(diff, ("#3A3A4A", "#E8E8E8"))
        self.lbl_difficulty.setText(f"  {diff.capitalize()}  ")
        self.lbl_difficulty.setStyleSheet(f"""
            QLabel {{
                background: {bg};
                color: {fg};
                padding: 2px 10px;
                border-radius: 10px;
                font-size: 11px;
                font-weight: 600;
            }}
        """)

        # Stufen-Badges
        self._clear_layout(self.stage_layout)
        stage_colors = {"EF": "#3498DB", "QP": "#9B59B6", "LK": "#E74C3C"}
        for stufe in db_ex.stufen:
            badge = QLabel(f"  {stufe}  ")
            col = stage_colors.get(stufe, "#3A3A4A")
            badge.setStyleSheet(f"""
                QLabel {{
                    background: {col};
                    color: white;
                    padding: 2px 10px;
                    border-radius: 10px;
                    font-size: 11px;
                    font-weight: 600;
                }}
            """)
            self.stage_layout.addWidget(badge)
        self.stage_layout.addStretch()

        # Frage
        self.lbl_question.setText(db_ex.frage)

        # Funktion
        if db_ex.funktion.strip():
            self.lbl_funktion.setText(f"<b>f(x) =</b> {db_ex.funktion}")
            self.lbl_funktion.setVisible(True)
        else:
            self.lbl_funktion.setVisible(False)

        # Eingabe zurücksetzen
        self.txt_answer.clear()
        self.txt_feedback.clear()
        self.btn_solution.setChecked(False)
        self.lbl_solution.setVisible(False)
        self.btn_solution.setText("Musterlösung anzeigen")

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _on_submit_clicked(self):
        if self.on_submit and self._current_db_ex:
            answer = self.txt_answer.text().strip()
            if answer:
                self.on_submit(self._current_db_ex, answer)

    def _on_next_clicked(self):
        if self.on_next:
            self.on_next()

    def _on_toggle_solution(self, checked: bool):
        if self._current_db_ex:
            if checked:
                self.lbl_solution.setText(self._current_db_ex.loesungsweg)
                self.lbl_solution.setVisible(True)
                self.btn_solution.setText("Musterlösung ausblenden")
            else:
                self.lbl_solution.setVisible(False)
                self.btn_solution.setText("Musterlösung anzeigen")

    def set_feedback(self, fb: Feedback):
        prefix = "✅  " if fb.correct else "❌  "
        color = "#27AE60" if fb.correct else "#E74C3C"
        self.txt_feedback.setHtml(
            f'<span style="color: {color}; font-weight: 600;">{prefix}</span>'
            f"{fb.message.replace(chr(10), '<br>')}"
        )

    def set_error(self, msg: str):
        self.txt_feedback.setHtml(
            f'<span style="color: #E74C3C;">⚠️ Fehler: {msg}</span>'
        )

    def set_loading(self, loading: bool):
        self.btn_submit.setEnabled(not loading)
        if loading:
            self.txt_feedback.setPlainText("⏳ KI-Lehrer prüft deine Antwort …")

    def update_progress(self, done: int, total: int):
        if total > 0:
            self.progress_bar.setValue(int(done * 100 / total))
            self.progress_bar.setFormat(f"Fortschritt: {done}/{total} gelöst (%p%)")
        else:
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("Fortschritt: 0/0")


class TopicTree(QTreeWidget):
    """Baum: Inhaltsfeld -> Thema -> Aufgaben."""

    # Eigene Datenrolle: Basis-Text ohne Count, damit der Filter die
    # sichtbare/gesamte Anzahl neu rendern kann (z. B. "(0/5)" statt "(5)").
    ROLE_BASE = Qt.ItemDataRole.UserRole + 1

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setIndentation(16)
        self.setRootIsDecorated(True)
        self.setAnimated(True)
        self.setExpandsOnDoubleClick(False)
        self.setStyleSheet("""
            QTreeWidget {
                background: #252535;
                border: 1px solid #3A3A4A;
                border-radius: 8px;
                color: #E8E8E8;
                outline: none;
            }
            QTreeWidget::item {
                padding: 8px 4px;
                border-radius: 4px;
            }
            QTreeWidget::item:hover {
                background: #303040;
            }
            QTreeWidget::item:selected {
                background: #FFB800;
                color: #1E1E2E;
                font-weight: 600;
            }
            QTreeWidget::branch {
                color: #A0A0B0;
            }
        """)

        self._db = get_db()
        self._build_tree()

        # Filter
        self.cmb_difficulty = QComboBox()
        self.cmb_difficulty.addItems(["Alle", "leicht", "mittel", "schwer"])
        self.cmb_difficulty.currentTextChanged.connect(self._apply_filter)

        self.cmb_stufe = QComboBox()
        self.cmb_stufe.addItems(["Alle Stufen", "EF", "QP", "LK"])
        self.cmb_stufe.currentTextChanged.connect(self._apply_filter)

    def _build_tree(self):
        self.clear()
        for infeld in self._db.inhaltsfelder():
            infeld_item = QTreeWidgetItem([infeld["name"]])
            infeld_item.setData(0, self.ROLE_BASE, infeld["name"])
            infeld_item.setData(
                0, Qt.ItemDataRole.UserRole, ("inhaltsfeld", infeld["id"])
            )
            infeld_item.setExpanded(True)
            self.addTopLevelItem(infeld_item)

            for thema in self._db.themen_fuer_inhaltsfeld(infeld["id"]):
                thema_item = QTreeWidgetItem([thema["name"]])
                thema_item.setData(0, self.ROLE_BASE, thema["name"])
                thema_item.setData(0, Qt.ItemDataRole.UserRole, ("thema", thema["id"]))
                thema_item.setExpanded(True)
                infeld_item.addChild(thema_item)

                # Aufgaben als Kinder (optional, hier nur bei Klick laden)
                for ex in self._db.by_thema(thema["id"]):
                    ex_item = QTreeWidgetItem([f"• {ex.thema}"])
                    ex_item.setData(
                        0, Qt.ItemDataRole.UserRole, ("aufgabe", ex.aufgabe_id)
                    )
                    ex_item.setToolTip(
                        0, f"{ex.schwierigkeit} • {', '.join(ex.stufen)}"
                    )
                    thema_item.addChild(ex_item)
        self._update_counts()

    def _count_visible(self, item) -> tuple[int, int]:
        """(sichtbare, gesamte) Aufgaben unterhalb eines Items."""
        visible = total = 0
        for i in range(item.childCount()):
            child = item.child(i)
            data = child.data(0, Qt.ItemDataRole.UserRole)
            if data and data[0] == "aufgabe":
                total += 1
                if not child.isHidden():
                    visible += 1
            else:
                v, t = self._count_visible(child)
                visible += v
                total += t
        return visible, total

    def _update_counts(self):
        """Schreibt die Anzahl in die Labels: ungefiltert (N), gefiltert (sichtbar/N)."""
        # Combos existieren beim ersten _build_tree() noch nicht -> Default "ungefiltert"
        diff = (
            self.cmb_difficulty.currentText()
            if hasattr(self, "cmb_difficulty")
            else "Alle"
        )
        stufe = (
            self.cmb_stufe.currentText()
            if hasattr(self, "cmb_stufe")
            else "Alle Stufen"
        )
        filtered = diff != "Alle" or stufe != "Alle Stufen"

        def recurse(item):
            for i in range(item.childCount()):
                recurse(item.child(i))
            data = item.data(0, Qt.ItemDataRole.UserRole)
            if not data or data[0] == "aufgabe":
                return
            base = item.data(0, self.ROLE_BASE) or item.text(0)
            visible, total = self._count_visible(item)
            if filtered:
                item.setText(0, f"{base} ({visible}/{total})")
            else:
                item.setText(0, f"{base} ({total})")

        for i in range(self.topLevelItemCount()):
            recurse(self.topLevelItem(i))

    def _apply_filter(self):
        diff = self.cmb_difficulty.currentText()
        stufe = self.cmb_stufe.currentText()

        def matches(item) -> bool:
            data = item.data(0, Qt.ItemDataRole.UserRole)
            if not data:
                return True  # Inhaltsfeld/Thema immer anzeigen
            typ, val = data
            if typ != "aufgabe":
                return True
            ex = self._db.get(val)
            if not ex:
                return True
            if diff != "Alle" and ex.schwierigkeit != diff:
                return False
            if stufe != "Alle Stufen" and stufe not in ex.stufen:
                return False
            return True

        def recurse(item):
            visible = matches(item)
            any_child_visible = False
            for i in range(item.childCount()):
                child = item.child(i)
                child_vis = recurse(child)
                any_child_visible = any_child_visible or child_vis
            # Eltern sichtbar, wenn Kind sichtbar
            if not visible and any_child_visible:
                visible = True
            item.setHidden(not visible)
            return visible

        for i in range(self.topLevelItemCount()):
            recurse(self.topLevelItem(i))
        self._update_counts()

    def get_selected_exercise(self) -> DBExercise | None:
        items = self.selectedItems()
        if not items:
            return None
        item = items[0]
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if data and data[0] == "aufgabe":
            return self._db.get(data[1])
        return None


class ExerciseWidget(QWidget):
    """Tab 2: Übungen mit NRW-Abitur-Datenbank."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tutor = get_tutor()
        self._db = get_db()
        self._current_db_ex: DBExercise | None = None
        self._worker: _Worker | None = None
        self._solved_ids: set[str] = set()
        self._setup_ui()
        self._load_progress()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # Splitter: Links Baum, Rechts Karte
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(2)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background: #3A3A4A;
            }
            QSplitter::handle:hover {
                background: #FFB800;
            }
        """)

        # Linke Seite: Filter + Baum
        left = QWidget()
        left.setMinimumWidth(320)
        left.setMaximumWidth(420)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)

        # Titel
        lbl_title = QLabel("NRW-Abitur-Themen")
        lbl_title.setProperty("heading", True)
        left_layout.addWidget(lbl_title)

        # Filter-Leiste
        filter_frame = QFrame()
        filter_frame.setStyleSheet(
            "background: #252535; border: 1px solid #3A3A4A; border-radius: 8px;"
        )
        fl = QVBoxLayout(filter_frame)
        fl.setContentsMargins(12, 10, 12, 10)
        fl.setSpacing(8)

        fl.addWidget(QLabel("Schwierigkeit:"))
        self.tree = TopicTree(self)
        fl.addWidget(self.tree.cmb_difficulty)
        fl.addWidget(QLabel("Stufe:"))
        fl.addWidget(self.tree.cmb_stufe)

        left_layout.addWidget(filter_frame)

        # Baum
        left_layout.addWidget(self.tree, 1)

        # Statistik unten
        self.lbl_stats = QLabel("0 von 0 Aufgaben gelöst")
        self.lbl_stats.setProperty("muted", True)
        left_layout.addWidget(self.lbl_stats)

        # Rechte Seite: Aufgabenkarte
        self.card = ExerciseCard()
        self.card.on_submit = self._on_submit
        self.card.on_next = self._on_next

        splitter.addWidget(left)
        splitter.addWidget(self.card)
        splitter.setSizes([350, 650])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        layout.addWidget(splitter, 1)

        self.setLayout(layout)

        # Baum-Selektion
        self.tree.itemSelectionChanged.connect(self._on_tree_selection)
        # Filter-Persistenz
        self.tree.cmb_difficulty.currentTextChanged.connect(
            lambda _=None: self._save_exercise_state()
        )
        self.tree.cmb_stufe.currentTextChanged.connect(
            lambda _=None: self._save_exercise_state()
        )

    def _load_progress(self):
        """Lädt Fortschritt (gelöste IDs), Filter und zuletzt gewählte Aufgabe."""
        st = get_state().load()["exercise"]
        self._solved_ids = set(st.get("solved", []))
        diff = st.get("filter_diff", "Alle")
        stufe = st.get("filter_stufe", "Alle Stufen")
        idx_d = self.tree.cmb_difficulty.findText(diff)
        if idx_d >= 0:
            self.tree.cmb_difficulty.setCurrentIndex(idx_d)
        idx_s = self.tree.cmb_stufe.findText(stufe)
        if idx_s >= 0:
            self.tree.cmb_stufe.setCurrentIndex(idx_s)
        self.tree._apply_filter()
        self._update_stats()
        # zuletzt gewählte Aufgabe wieder selektieren
        cur = st.get("current_id")
        if cur:
            ex = self._db.get(cur)
            if ex:
                self._select_exercise_in_tree(cur)
                self._current_db_ex = ex
                self.card.set_exercise(ex)
                self.card.update_progress(len(self._solved_ids), len(self._db.all()))

    def _select_exercise_in_tree(self, aufgabe_id: str):
        """Selektiert die Aufgabe mit dieser ID im Baum (erweitert Eltern)."""

        def recurse(item):
            data = item.data(0, Qt.ItemDataRole.UserRole)
            if data and data[0] == "aufgabe" and data[1] == aufgabe_id:
                self.tree.setCurrentItem(item)
                parent = item.parent()
                while parent:
                    parent.setExpanded(True)
                    parent = parent.parent()
                return True
            for i in range(item.childCount()):
                if recurse(item.child(i)):
                    return True
            return False

        for i in range(self.tree.topLevelItemCount()):
            if recurse(self.tree.topLevelItem(i)):
                break

    def _save_exercise_state(self):
        get_state().update(
            "exercise",
            {
                "current_id": self._current_db_ex.aufgabe_id
                if self._current_db_ex
                else None,
                "solved": sorted(self._solved_ids),
                "filter_diff": self.tree.cmb_difficulty.currentText(),
                "filter_stufe": self.tree.cmb_stufe.currentText(),
            },
        )

    def _update_stats(self):
        total = len(self._db.all())
        done = len(self._solved_ids)
        self.lbl_stats.setText(f"{done} von {total} Aufgaben gelöst")
        if self._current_db_ex:
            self.card.update_progress(done, total)

    def _on_tree_selection(self):
        ex = self.tree.get_selected_exercise()
        if ex:
            self._current_db_ex = ex
            self.card.set_exercise(ex)
            self.card.update_progress(len(self._solved_ids), len(self._db.all()))
            self._save_exercise_state()

    def _on_submit(self, db_ex: DBExercise, answer: str):
        self.card.set_loading(True)
        ex = _db_to_exercise(db_ex)

        self._worker = _Worker(self._tutor, ex, answer)
        self._worker.done.connect(self._on_feedback)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_next(self):
        # Nächste ungelöste Aufgabe im aktuellen Thema suchen
        if not self._current_db_ex:
            return
        current_idx = -1
        themen_exs = self._db.by_thema(self._current_db_ex.thema_id)
        for i, ex in enumerate(themen_exs):
            if ex.aufgabe_id == self._current_db_ex.aufgabe_id:
                current_idx = i
                break
        # Nächste im gleichen Thema
        next_ex = None
        for i in range(current_idx + 1, len(themen_exs)):
            if themen_exs[i].aufgabe_id not in self._solved_ids:
                next_ex = themen_exs[i]
                break
        # Wenn keine im Thema, erstes ungelöstes insgesamt
        if not next_ex:
            for ex in self._db.all():
                if ex.aufgabe_id not in self._solved_ids:
                    next_ex = ex
                    break
        if next_ex:
            self._select_exercise_in_tree(next_ex.aufgabe_id)

    @Slot(Feedback)
    def _on_feedback(self, fb: Feedback):
        self.card.set_loading(False)
        self.card.set_feedback(fb)
        if fb.correct and self._current_db_ex:
            self._solved_ids.add(self._current_db_ex.aufgabe_id)
            self._update_stats()
            self._save_exercise_state()

    @Slot(str)
    def _on_error(self, msg: str):
        self.card.set_loading(False)
        self.card.set_error(msg)
