"""TDD-Tests für app/tutor/tutor.py (ohne echten OpenCode-Aufruf)."""

from unittest.mock import patch

import pytest

from app.tutor.opencode_client import OpenCodeError
from app.tutor.tutor import Tutor, get_tutor


def test_tutor_singleton():
    t1 = get_tutor()
    t2 = get_tutor()
    assert t1 is t2


def test_tutor_has_all_exercises():
    t = Tutor()
    exs = t.all_exercises()
    assert len(exs) == 7
    themes = {e.thema for e in exs}
    assert themes == {
        "nullstellen",
        "ableiten",
        "integrieren",
        "symmetrie",
        "extrempunkte",
        "wendepunkte",
        "tangente",
    }


def test_check_correct_without_ai():
    t = Tutor()
    e = t.get_exercise("ableiten")
    with patch("app.tutor.tutor.ask", side_effect=OpenCodeError("no ai")):
        fb = t.check(e, e.expected)
    assert fb.correct is True
    assert "Richtig" in fb.message


def test_check_wrong_without_ai():
    t = Tutor()
    e = t.get_exercise("ableiten")
    with patch("app.tutor.tutor.ask", side_effect=OpenCodeError("no ai")):
        fb = t.check(e, "falsch")
    assert fb.correct is False
    assert "Falsch" in fb.message
    assert e.expected in fb.message
    assert e.loesungsweg in fb.message


def test_check_calls_ai_when_available():
    t = Tutor()
    e = t.get_exercise("ableiten")
    with patch(
        "app.tutor.tutor.ask", return_value=("KI sagt: super!", "s1")
    ) as mock_ask:
        fb = t.check(e, e.expected)
    assert fb.correct is True
    assert fb.message == "KI sagt: super!"
    mock_ask.assert_called_once()


def test_get_exercise_raises_on_unknown():
    t = Tutor()
    with pytest.raises(KeyError):
        t.get_exercise("gibts_nicht")
