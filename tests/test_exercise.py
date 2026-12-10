"""TDD-Tests für app/tutor/exercise.py (Aufgabengenerator + Feedback-Prompt)."""

from app.tutor.exercise import generate_exercises, build_feedback_prompt
from app.tutor.answer_check import answers_match
from app.math.polynomial import parse_term


THEMES = {"nullstellen", "ableiten", "integrieren", "symmetrie",
          "extrempunkte", "wendepunkte", "tangente"}


def test_every_theme_covered():
    exs = generate_exercises()
    assert {e.thema for e in exs} == THEMES


def test_exercises_have_complete_fields():
    for e in generate_exercises():
        assert e.frage.strip(), e.thema
        assert e.expected.strip(), e.thema
        assert e.loesungsweg.strip(), e.thema
        assert e.funktion.strip(), e.thema


def test_expected_answers_match_themselves():
    # Die Musterlösung muss die eigene Prüfung bestehen (Konsistenz mit answer_check).
    for e in generate_exercises():
        assert answers_match(e.expected, e.expected), e.thema


def test_expected_answers_are_correct():
    exs = {e.thema: e for e in generate_exercises()}
    assert answers_match(exs["nullstellen"].expected, "(0|0), (1,5|0)")
    # Beispielfunktion: f(x) = 2x^3 - 3x^2
    assert answers_match(exs["ableiten"].expected, "6x^2 - 6x")
    assert answers_match(exs["integrieren"].expected, "2x^3 - 3x^2")
    assert answers_match(exs["symmetrie"].expected, "keine")
    assert answers_match(exs["extrempunkte"].expected, "(0|0), (1|-1)")
    assert answers_match(exs["wendepunkte"].expected, "(0,5|-0,5)")
    assert answers_match(exs["tangente"].expected, "y = 12x - 20")


def test_wrong_answers_do_not_match():
    exs = {e.thema: e for e in generate_exercises()}
    assert not answers_match("5", exs["nullstellen"].expected)
    assert not answers_match("x^2", exs["ableiten"].expected)
    assert not answers_match("falsch", exs["symmetrie"].expected)


def test_feedback_prompt_contains_context():
    e = generate_exercises()[0]
    p_correct = build_feedback_prompt(e, e.expected, correct=True)
    p_wrong = build_feedback_prompt(e, "falsch", correct=False)
    assert e.frage in p_correct
    assert e.loesungsweg in p_wrong
    assert "falsch" in p_wrong.lower() or "Falsch" in p_wrong


def test_exercise_function_is_parseable():
    for e in generate_exercises():
        poly = parse_term(e.funktion)  # darf nicht werfen
        assert poly.degree() >= 1
