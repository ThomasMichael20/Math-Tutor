"""Antwort-Prüfung für den Mathe-Tutor.

Vergleicht Schülerantworten mathematisch (nicht textuell):
- Zahlen: Toleranzvergleich
- Terme: sympy-Äquivalenz (z. B. '2(x+1)' == '2x+2')
- Punktlisten: '(-1|2), (3|4)' == Menge von Punkten
- Mengen/Kommagetrennt: Reihenfolge egal
"""

from __future__ import annotations

import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

x = sp.symbols("x")
_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)

_COMMA_DECIMAL = re.compile(r"(?<![\d.])(\d+),(\d+)(?![\d.])")
_PAREN_RE = re.compile(r"\(([^()]+)\)")
_NUMBER_RE = re.compile(r"^[+-]?(\d+([.,]\d+)?|\.\d+)([eE][+-]?\d+)?$")


def _clean(s: str) -> str:
    return _COMMA_DECIMAL.sub(r"\1.\2", s.strip())


def _to_float(s: str) -> float | None:
    s = _clean(s)
    if not _NUMBER_RE.match(s):
        return None
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


_ALLOWED_SYMBOLS = {"x", "pi", "e", "E"}


def _parse_expr(s: str) -> sp.Expr | None:
    try:
        cleaned = _clean(s).replace("^", "**")
        # Führenden Koeffizienten '0x'/'0 x' entfernen: '0x - 2' -> '-2'
        cleaned = re.sub(r"(?<![\d.])0\s*\*?\s*x(?![\w])", "0", cleaned)
        cleaned = (
            re.sub(r"(?<![\d.])0(?![\d.\w])", "", cleaned)
            if cleaned.strip() in ("0x", "0 x", "0*x")
            else cleaned
        )
        expr = parse_expr(cleaned, local_dict={"x": x}, transformations=_TRANSFORMS)
        # Nur erlaubte Symbole zulassen — sonst ist es Freitext ("gerade")
        free = {str(sym) for sym in expr.free_symbols}
        if not free <= _ALLOWED_SYMBOLS:
            return None
        return expr
    except Exception:
        return None


def _parse_points(s: str) -> list[tuple[sp.Expr, ...]] | None:
    """'(-1|2), (3|4)' oder '(1, 2, 3)' -> Tupel von sympy-Ausdrücken pro Klammer."""
    s = _clean(s)  # Dezimalkommas zuerst normalisieren (0,5 -> 0.5)
    groups = _PAREN_RE.findall(s)
    if not groups:
        return None
    # Prüfen, dass der gesamte String nur aus Klammergruppen + Trennern besteht
    rest = _PAREN_RE.sub("", s).replace(",", "").replace("|", "").strip()
    if rest != "":
        return None
    out: list[tuple[sp.Expr, ...]] = []
    dims: set[int] = set()
    for g in groups:
        parts = [p.strip() for p in re.split(r"[|,]", g) if p.strip() != ""]
        if len(parts) < 2:
            return None
        dims.add(len(parts))
        exprs = []
        for p in parts:
            e = _parse_expr(p)
            if e is None:
                return None
            exprs.append(e)
        out.append(tuple(exprs))
    if len(dims) != 1:  # gemischte Dimensionen (2D vs. 3D) sind kein valider Vergleich
        return None
    return out


_Y_EQ_RE = re.compile(r"^y\s*=\s*(.+)$", re.IGNORECASE)


def _strip_y_equals(s: str) -> str:
    """'y = 4x - 4' -> '4x - 4' (für Tangentengleichungen)."""
    m = _Y_EQ_RE.match(s.strip())
    return m.group(1).strip() if m else s


def answers_match(user_answer: str, expected: str, tol: float = 1e-6) -> bool:
    """True, wenn die Schülerantwort mathematisch zur erwarteten Antwort passt."""
    ua, ex = user_answer.strip(), expected.strip()
    if ua == "" or ex == "":
        return False

    # Tangentengleichungen: führendes 'y =' bei beiden Seiten entfernen
    ua, ex = _strip_y_equals(ua), _strip_y_equals(ex)

    # 1) Beide reine Zahlen?
    fu, fe = _to_float(ua), _to_float(ex)
    if fu is not None and fe is not None:
        return abs(fu - fe) <= tol

    # 2) Beide Punkt-/Vektorlisten?
    pu, pe = _parse_points(ua), _parse_points(ex)
    if pu is not None and pe is not None:
        if len(pu) != len(pe):
            return False

        # als Mengen vergleichen (Reihenfolge egal)
        def key(p):
            return tuple(sp.nsimplify(sp.simplify(c)) for c in p)

        set_u = {key(p) for p in pu}
        set_e = {key(p) for p in pe}
        return set_u == set_e

    # 3) Sympy-Äquivalenz der Terme (deckelt auch Zahl vs. Term wie "6" vs. "2*3")
    eu, ee = _parse_expr(ua), _parse_expr(ex)
    if eu is not None and ee is not None:
        return sp.simplify(eu - ee) == 0

    # 4) Textvergleich (case-insensitive) als Fallback — nur wenn
    #    mindestens einer der beiden kein parsebarer Mathe-Ausdruck ist
    if eu is None or ee is None:
        return ua.lower() == ex.lower()
    return False
