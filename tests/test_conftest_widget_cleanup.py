"""Regression: verwaiste Top-Level-QWidgets dürfen den pytest-Prozess nicht crashen.

Verifiziert: 2x ChatWidget ohne Referenz + später show() -> sporadisch
rc=3221226505/3221225477 nach grünem Lauf. Die autouse-Fixture _cleanup_qwidgets
in conftest.py zerstört Top-Level-Widgets per deleteLater() nach jedem Test.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget

from app.gui.chat_widget import ChatWidget

_app = QApplication.instance() or QApplication([])


def test_zwei_chat_widgets_werden_vom_cleanup_erfasst():
    """ChatWidgets ohne gehaltene Referenz — conftest-Fixture muss sie aufräumen."""
    before = len(
        [w for w in QApplication.topLevelWidgets() if isinstance(w, ChatWidget)]
    )
    for _ in range(2):
        ChatWidget()
    top = [w for w in QApplication.topLevelWidgets() if isinstance(w, ChatWidget)]
    assert len(top) == before + 2


def test_generic_widget_show_nach_chat_widgets():
    """show() nach ChatWidgets — früher flaky Crash beim Prozessende (jetzt rc=0)."""
    for _ in range(2):
        ChatWidget()
    g = QWidget()
    QVBoxLayout(g).addWidget(QLabel("x"))
    g.show()
    _app.processEvents()
    g.close()
