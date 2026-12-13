"""Übungslogik: Aufgabentypen für ganzrationale Funktionen.

Jeder Typ liefert ein Exercise mit Frage, Musterlösung (expected) und Rechenweg
(loesungsweg). Die erwartete Antwort wird mit app.tutor.answer_check.answers_match
geprüft. Wird von app/tutor/tutor.py und app/gui/exercise_widget.py genutzt.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.math.polynomial import (
    antiderivative,
    critical_points,
    derivative,
    inflection_points,
    parse_term,
    roots,
    symmetry,
    tangent_line,
    to_string,
)


@dataclass(frozen=True)
class Exercise:
    thema: str
    funktion: str
    frage: str
    expected: str
    loesungsweg: str


def _fmt_num(v: float) -> str:
    return f"{v:.6g}"


def _fmt_points(pts: list[tuple[float, ...]]) -> str:
    return ", ".join("(" + "|".join(_fmt_num(v) for v in p) + ")" for p in pts)


def generate_exercises() -> list[Exercise]:
    """Die 7 festen Aufgabentypen auf f(x) = x^3 - 3x (durchgerechnet)."""
    fx = "x^3 - 3x"
    p = parse_term(fx)
    exs: list[Exercise] = []

    r = roots(p)
    exs.append(
        Exercise(
            thema="nullstellen",
            funktion=fx,
            frage=f"Bestimme die Nullstellen von f(x) = {fx}. Antworte als kommagetrennte Liste, z. B. '-1, 2'.",
            expected=", ".join(_fmt_num(v) for v in r),
            loesungsweg="f(x) = x^3 - 3x = x(x^2 - 3) = 0 -> x = 0 oder x^2 = 3 -> x = ±sqrt(3) ≈ ±1,732.",
        )
    )

    exs.append(
        Exercise(
            thema="ableiten",
            funktion=fx,
            frage=f"Bilde die 1. Ableitung von f(x) = {fx}. Antworte mit dem Term, z. B. '6x^2 - 1'.",
            expected=to_string(derivative(p)),
            loesungsweg="f'(x) = 3x^2 - 3 (Potenzregel: x^3 -> 3x^2, -3x -> -3).",
        )
    )

    exs.append(
        Exercise(
            thema="integrieren",
            funktion=fx,
            frage=f"Bilde die 1. Stammfunktion (C=0) von f(x) = {fx}. Antworte mit dem Term.",
            expected=to_string(antiderivative(p)),
            loesungsweg="F(x) = x^4/4 - 3x^2/2 + C, mit C=0: F(x) = x^4/4 - 3x^2/2.",
        )
    )

    sym = symmetry(p)
    sym_text = {"even": "gerade", "odd": "ungerade", "none": "keine"}[sym]
    exs.append(
        Exercise(
            thema="symmetrie",
            funktion=fx,
            frage=f"Welche Symmetrie hat f(x) = {fx}? Antworte mit 'gerade', 'ungerade' oder 'keine'.",
            expected=sym_text,
            loesungsweg="f(-x) = -x^3 + 3x = -(x^3 - 3x) = -f(x) -> punktsymmetrisch zum Ursprung (ungerade).",
        )
    )

    cp = critical_points(p)
    exs.append(
        Exercise(
            thema="extrempunkte",
            funktion=fx,
            frage=f"Bestimme die Extrempunkte von f(x) = {fx}. Antworte als Punktliste, z. B. '(-1|2), (1|-2)'.",
            expected=_fmt_points([(x, y) for x, y, _ in cp]),
            loesungsweg="f'(x) = 3x^2 - 3 = 0 -> x = ±1. f''(x) = 6x: f''(-1) = -6 < 0 -> Hochpunkt (-1|2); f''(1) = 6 > 0 -> Tiefpunkt (1|-2).",
        )
    )

    ip = inflection_points(p)
    exs.append(
        Exercise(
            thema="wendepunkte",
            funktion=fx,
            frage=f"Bestimme die Wendepunkte von f(x) = {fx}. Antworte als Punktliste, z. B. '(0|1)'.",
            expected=_fmt_points(ip),
            loesungsweg="f''(x) = 6x = 0 -> x = 0. Vorzeichenwechsel von f'' bei 0 -> Wendepunkt (0|0), Krümmung wechselt.",
        )
    )

    m, b = tangent_line(p, 1.0)
    m_s, b_s = _fmt_num(m), _fmt_num(b)
    b_sign = " + " if not b_s.startswith("-") else " - "
    b_abs = b_s.lstrip("-")
    expected_tangent = f"y = {m_s}x{b_sign}{b_abs}"
    exs.append(
        Exercise(
            thema="tangente",
            funktion=fx,
            frage=f"Bestimme die Tangente an f(x) = {fx} an der Stelle x = 1. Antworte als 'y = mx + b', z. B. 'y = 4x - 4'.",
            expected=expected_tangent,
            loesungsweg="m = f'(1) = 3*1^2 - 3 = 0. Berührpunkt: f(1) = -2. t(x) = 0*(x-1) - 2 = -2 -> y = -2 (waagerechte Tangente im Tiefpunkt).",
        )
    )

    return exs


def build_feedback_prompt(exercise: Exercise, user_answer: str, correct: bool) -> str:
    """Prompt für den KI-Lehrer: Bewertung + Erklärung des Rechenwegs."""
    verdict = "RICHTIG" if correct else "FALSCH"
    return (
        f"Du bist ein freundlicher Mathe-Nachhilfelehrer (deutsch, junge Erwachsene 18-25, "
        f"Schritt-fuer-Schritt-Erklaerungen mit konkretem Rechenbeispiel).\n\n"
        f"Aufgabe: {exercise.frage}\n"
        f"Funktion: f(x) = {exercise.funktion}\n"
        f"Antwort des Schülers: {user_answer}\n"
        f"Musterlösung: {exercise.expected}\n"
        f"Bewertung: {verdict}\n\n"
        f"Gib kurzes Feedback (1-2 Sätze). Bei FALSCH erkläre zusätzlich den vollständigen "
        f"Rechenweg Schritt für Schritt mit eingesetzten Zahlen.\n"
        f"Rechenweg (Referenz): {exercise.loesungsweg}"
    )
