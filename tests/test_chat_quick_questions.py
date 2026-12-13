"""TDD-Tests für Quick-Fragen im Chat (Frage + Beispiel-Antwort als Paar) und System-Prompt."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app.gui.chat_widget import _SYSTEM_PROMPT, QUICK_QUESTIONS, ChatWidget

_app = QApplication.instance() or QApplication([])


def test_quick_questions_als_frage_antwort_paar():
    assert len(QUICK_QUESTIONS) >= 1
    for entry in QUICK_QUESTIONS:
        assert isinstance(entry, dict)
        assert entry.get("question")
        assert entry.get("demo_answer")
    assert any("Extremwert" in e["question"] for e in QUICK_QUESTIONS)


def test_demo_antwort_enthaelt_konkretes_rechenbeispiel():
    demo = next(e for e in QUICK_QUESTIONS if "Extremwert" in e["question"])[
        "demo_answer"
    ]
    assert "G'(x)" in demo or "f'(x)" in demo  # Ableitung im Beispiel
    assert "150" in demo  # konkretes Ergebnis (max. Gewinn in EUR)


def test_system_prompt_zielgruppe_beispiel_alltag():
    p = _SYSTEM_PROMPT.lower()
    assert "jungen erwachsenen" in p
    assert "rechenbeispiel" in p
    assert "wirtschaft" in p or "alltag" in p


def test_quick_question_buttons_nicht_sichtbar():
    """Es gibt KEINE Quick-Fragen-Buttons über der Eingabe (vom User so gewünscht)."""
    w = ChatWidget()
    assert w.quick_buttons == []
    # kein Blitz-Button im Widget auffindbar
    from PySide6.QtWidgets import QPushButton

    for b in w.findChildren(QPushButton):
        assert "⚡" not in b.text()
        assert "Extremwert" not in b.text()
