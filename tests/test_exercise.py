"""Tests für app/tutor/exercise.py (7 feste Aufgabentypen + Feedback-Prompt)."""

from app.tutor.answer_check import answers_match
from app.tutor.exercise import build_feedback_prompt, generate_exercises


def test_seven_exercise_types():
    exs = generate_exercises()
    assert len(exs) == 7
    themen = {e.thema for e in exs}
    assert themen == {
        "nullstellen",
        "ableiten",
        "integrieren",
        "symmetrie",
        "extrempunkte",
        "wendepunkte",
        "tangente",
    }


def test_each_expected_matches_itself_and_known_variant():
    by_thema = {e.thema: e for e in generate_exercises()}
    assert answers_match(by_thema["nullstellen"].expected, "-1.73205, 0, 1.73205")
    assert answers_match(by_thema["ableiten"].expected, "3x^2 - 3")
    assert answers_match(by_thema["integrieren"].expected, "x^4/4 - 3x^2/2")
    assert answers_match(by_thema["symmetrie"].expected, "ungerade")
    assert answers_match(by_thema["extrempunkte"].expected, "(-1|2), (1|-2)")
    assert answers_match(
        by_thema["extrempunkte"].expected, "(1|-2), (-1|2)"
    )  # Reihenfolge egal
    assert answers_match(by_thema["wendepunkte"].expected, "(0|0)")
    assert answers_match(by_thema["tangente"].expected, "y = 0x - 2")
    assert answers_match(by_thema["tangente"].expected, "y = -2")


def test_wrong_answers_do_not_match():
    by_thema = {e.thema: e for e in generate_exercises()}
    assert not answers_match("falsch", by_thema["ableiten"].expected)
    assert not answers_match("(1|3)", by_thema["extrempunkte"].expected)


def test_build_feedback_prompt_contains_context():
    e = generate_exercises()[0]
    p = build_feedback_prompt(e, "meine Antwort", correct=False)
    assert "FALSCH" in p
    assert e.frage in p
    assert e.expected in p
    assert e.loesungsweg in p
    assert "meine Antwort" in p
    p_ok = build_feedback_prompt(e, "x", correct=True)
    assert "RICHTIG" in p_ok
