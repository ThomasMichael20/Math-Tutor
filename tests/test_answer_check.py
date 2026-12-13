"""TDD-Tests für app/tutor/answer_check.py."""

from app.tutor.answer_check import answers_match

# --- Zahlen ---


def test_numbers_exact():
    assert answers_match("3", "3")
    assert answers_match("-2.5", "-2,5")
    assert answers_match("1e2", "100")


def test_numbers_tolerance():
    assert answers_match("3.14159", "3.141592", tol=1e-4)
    assert not answers_match("3.14", "3.15", tol=1e-3)


def test_number_vs_text():
    assert not answers_match("drei", "3")
    assert not answers_match("", "3")


# --- Terme (sympy-Äquivalenz) ---


def test_terms_equivalent():
    assert answers_match("2x+2", "2(x+1)")
    assert answers_match("x^2+2x+1", "(x+1)^2")
    assert answers_match("6x^2-1", "6*x*x - 1")
    assert not answers_match("2x+3", "2x+2")


# --- Punktlisten ---


def test_points_same_order():
    assert answers_match("(-1|2), (3|4)", "(-1|2), (3|4)")


def test_points_any_order():
    assert answers_match("(3|4), (-1|2)", "(-1|2), (3|4)")


def test_points_equivalent_math():
    assert answers_match("(1/2|2)", "(0,5|2)")
    assert not answers_match("(1|2), (3|4)", "(1|2)")
    assert not answers_match("(1|2)", "(1|3)")


# --- Fallback Text ---


def test_text_fallback():
    assert answers_match("gerade", "Gerade")
    assert not answers_match("ungerade", "gerade")


# --- Tangentengleichungen ---


def test_tangent_y_equals_stripped():
    assert answers_match("y = 4x - 4", "4x - 4")
    assert answers_match("y = -2", "y = 0x - 2")
    assert answers_match("y = 0x - 2", "y = -2")
    assert answers_match("Y = 3x^2", "3x^2")
    assert not answers_match("y = 4x - 4", "y = 4x - 5")


# --- Zahl vs. Term (numerische Kreuzprüfung) ---


def test_number_vs_term_numeric():
    # "6" soll zu "2*3" passen, "x=2" zu "2"
    assert answers_match("6", "2*3")
    assert answers_match("2*3", "6")
    assert not answers_match("5", "2*3")


# --- Vektorlisten (a, b, c) ---


def test_vector_lists():
    assert answers_match("(1, 2, 3)", "(1|2|3)")
    assert answers_match("(1, 2, 3), (4, 5, 6)", "(4|5|6), (1|2|3)")
    assert not answers_match("(1, 2, 3)", "(1|2|4)")
    assert not answers_match("(1, 2)", "(1|2|3)")
