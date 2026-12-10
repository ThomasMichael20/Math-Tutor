"""Ganzrationale Funktionen (Polynome) — symbolisch mit sympy.

Funktionen:
- parse_term: String -> sympy-Polynom in x
- evaluate: Polynom + x-Wert -> y-Wert
- derivative: 1. Ableitung als Polynom
- antiderivative: 1. Stammfunktion (C=0) als Polynom
- roots: Nullstellen (reell)
- critical_points: Extrempunkte (Ableitung=0, Vorzeichenwechsel)
- inflection_points: Wendepunkte (2. Ableitung=0, Vorzeichenwechsel)
- symmetry: "even" | "odd" | "none"
- tangent_line: Tangente an x0 -> (m, b) für y = m*x + b
- to_string: Polynom -> lesbarer Term (z. B. "2x^3 - x + 4")
"""

from __future__ import annotations

import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, implicit_multiplication_application,
)
from typing import List, Tuple

x = sp.symbols('x', real=True)

_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)

# Dezimalkomma erlauben: "2,5x" -> "2.5x"
_COMMA_RE = re.compile(r'(?<![\d.])(\d+),(\d+)(?![\d.])')


def parse_term(term: str) -> sp.Poly:
    """Parset einen Funktionsterm (z. B. '2x^3 - x + 4') zu sympy-Polynom in x."""
    cleaned = _COMMA_RE.sub(r'\1.\2', term.strip())
    cleaned = cleaned.replace('^', '**')
    expr = parse_expr(cleaned, local_dict={'x': x}, transformations=_TRANSFORMS)
    return sp.Poly(expr, x, domain='QQ')


def evaluate(poly: sp.Poly, x_val: float) -> float:
    """Berechnet y = p(x_val)."""
    return float(poly.eval(x_val))


def derivative(poly: sp.Poly) -> sp.Poly:
    """1. Ableitung als Polynom."""
    return sp.Poly(sp.diff(poly.as_expr(), x), x, domain='QQ')


def antiderivative(poly: sp.Poly) -> sp.Poly:
    """1. Stammfunktion (Integrationskonstante C = 0)."""
    return sp.Poly(sp.integrate(poly.as_expr(), x), x, domain='QQ')


def roots(poly: sp.Poly) -> List[float]:
    """Reelle Nullstellen (jede nur einmal, auch bei mehrfachen). Konstantes Polynom -> []."""
    if poly.degree() == 0:
        return []
    try:
        sols = sp.nroots(poly.as_expr())
    except Exception:
        # nroots konvergiert nicht fuer jedes Polynom -> exakter Fallback
        sols = list(sp.roots(poly.as_expr(), x).keys())
    real = sorted(float(sp.re(sol.evalf())) for sol in sols if abs(sp.im(sol.evalf())) < 1e-10)
    # Mehrfache Nullstellen zusammenfassen
    out: List[float] = []
    for v in real:
        if not out or abs(v - out[-1]) > 1e-8:
            out.append(v)
    return out


def critical_points(poly: sp.Poly) -> List[Tuple[float, float, str]]:
    """Extrempunkte: (x, y, Art) mit Art in {'max', 'min'}."""
    deriv = derivative(poly)
    cand = roots(deriv)
    res = []
    for xc in cand:
        yc = evaluate(poly, xc)
        # Vorzeichenwechsel der 1. Ableitung prüfen
        eps = 1e-6
        left = evaluate(deriv, xc - eps)
        right = evaluate(deriv, xc + eps)
        if left > 0 and right < 0:
            art = 'max'
        elif left < 0 and right > 0:
            art = 'min'
        else:
            continue
        res.append((xc, yc, art))
    return res


def inflection_points(poly: sp.Poly) -> List[Tuple[float, float]]:
    """Wendepunkte: (x, y) wo 2. Ableitung Vorzeichen wechselt."""
    deriv2 = derivative(derivative(poly))
    cand = roots(deriv2)
    res = []
    for xc in cand:
        eps = 1e-6
        left = evaluate(deriv2, xc - eps)
        right = evaluate(deriv2, xc + eps)
        if left * right < 0:
            yc = evaluate(poly, xc)
            res.append((xc, yc))
    return res


def symmetry(poly: sp.Poly) -> str:
    """Symmetrie: 'even' (achsen), 'odd' (punktsymmetrisch zum Ursprung), 'none'."""
    expr = poly.as_expr()
    if sp.simplify(expr - expr.subs(x, -x)) == 0:
        return 'even'
    if sp.simplify(expr + expr.subs(x, -x)) == 0:
        return 'odd'
    return 'none'


def tangent_line(poly: sp.Poly, x0: float) -> Tuple[float, float]:
    """Tangente an Stelle x0: gibt (Steigung m, y-Achsenabschnitt b) für y = m*x + b."""
    deriv = derivative(poly)
    m = evaluate(deriv, x0)
    y0 = evaluate(poly, x0)
    b = y0 - m * x0
    return m, b


def to_string(poly: sp.Poly) -> str:
    """Polynom als lesbaren Term (x statt x**1, ^ für Potenzen, ohne Dezimal-.0)."""
    expr = sp.expand(poly.as_expr())
    s = sp.sstr(expr).replace('**', '^').replace('*', '')
    # Dezimalbrüche ohne '.0' bei ganzen Zahlen: '2.0' -> '2'
    s = re.sub(r'(?<![\w.])(\d+)\.0(?![\d])', r'\1', s)
    # 'x^1' -> 'x'
    s = s.replace('x^1', 'x')
    # '+ -' -> '- '
    s = s.replace('+ -', '- ')
    return s
