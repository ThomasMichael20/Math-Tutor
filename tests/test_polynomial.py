"""TDD-Tests für app/math/polynomial.py."""

import pytest

from app.math.polynomial import (
    parse_term, evaluate, derivative, antiderivative, roots,
    critical_points, inflection_points, symmetry, tangent_line, to_string,
)


# --- parse_term / evaluate ---

def test_parse_and_evaluate():
    p = parse_term("2x^3 - x + 4")
    assert evaluate(p, 0) == pytest.approx(4.0)
    assert evaluate(p, 1) == pytest.approx(5.0)
    assert evaluate(p, -1) == pytest.approx(3.0)


def test_roots_degree5_no_convergence_fallback():
    """x^5 + x: sp.nroots wirft NoConvergence -> roots() muss trotzdem exakt antworten."""
    p = parse_term("x^5 + x")
    r = roots(p)
    assert r == pytest.approx([0.0], abs=1e-8)
    # Wendepunkte von x^5 + x (2. Abl. = 20x^3) ebenfalls ohne Absturz
    ip = inflection_points(p)
    assert ip == pytest.approx([(0.0, 0.0)], abs=1e-6)


def test_parse_invalid():
    with pytest.raises(Exception):
        parse_term("2x +* 3")


# --- derivative / antiderivative ---

def test_derivative():
    p = parse_term("2x^3 - x + 4")
    d = derivative(p)
    assert evaluate(d, 0) == pytest.approx(-1.0)
    assert evaluate(d, 1) == pytest.approx(5.0)
    assert to_string(d) == "6x^2 - 1"


def test_antiderivative():
    p = parse_term("6x^2 - 1")
    a = antiderivative(p)
    assert to_string(a) == "2x^3 - x"  # C = 0
    assert evaluate(a, 2) == pytest.approx(14.0)


# --- roots ---

def test_roots_linear():
    p = parse_term("2x - 4")
    assert roots(p) == pytest.approx([2.0])


def test_roots_quadratic():
    p = parse_term("x^2 - 1")
    assert roots(p) == pytest.approx([-1.0, 1.0])


def test_roots_none():
    p = parse_term("x^2 + 1")
    assert roots(p) == []


# --- critical_points ---

def test_critical_points_cubic():
    p = parse_term("x^3 - 3x")
    cp = critical_points(p)
    xs = sorted([c[0] for c in cp])
    assert xs == pytest.approx([-1.0, 1.0])
    arts = {round(c[0], 6): c[2] for c in cp}
    assert arts[-1.0] == 'max'
    assert arts[1.0] == 'min'


# --- inflection_points ---

def test_inflection_points_cubic():
    p = parse_term("x^3 - 3x")
    ip = inflection_points(p)
    assert len(ip) == 1
    assert ip[0][0] == pytest.approx(0.0)


def test_inflection_points_none_for_quadratic():
    p = parse_term("x^2")
    assert inflection_points(p) == []


# --- symmetry ---

def test_symmetry_even():
    assert symmetry(parse_term("x^2 + 1")) == 'even'


def test_symmetry_odd():
    assert symmetry(parse_term("x^3 - x")) == 'odd'


def test_symmetry_none():
    assert symmetry(parse_term("x^3 + x^2")) == 'none'


# --- tangent_line ---

def test_tangent_line():
    p = parse_term("x^2")
    m, b = tangent_line(p, 2.0)
    assert m == pytest.approx(4.0)
    assert b == pytest.approx(-4.0)  # y = 4x - 4 berührt x^2 bei x=2


# --- to_string ---

def test_to_string():
    assert to_string(parse_term("2x^3 - x + 4")) == "2x^3 - x + 4"
    assert to_string(parse_term("x")) == "x"
