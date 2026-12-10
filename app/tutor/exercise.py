"""Übungsaufgaben zum Thema ganzrationale Funktionen.

Jede Aufgabe hat: Thema, Funktion, Frage, erwartete Antwort (für answer_check),
Rechenweg (für das KI-Feedback bei Fehlern).
"""

from __future__ import annotations

from dataclasses import dataclass

from app.math.polynomial import (
    parse_term, to_string, derivative, antiderivative, roots,
    critical_points, inflection_points, symmetry, tangent_line,
)


@dataclass(frozen=True)
class Exercise:
    thema: str
    funktion: str
    frage: str
    expected: str
    loesungsweg: str


def _fmt_points(points) -> str:
    return ", ".join(f"({x:.6g}|{y:.6g})" for x, y in points)


def generate_exercises() -> list[Exercise]:
    """Eine Aufgabe pro Aufgabentyp, alles aus einer Beispielfunktion abgeleitet."""
    term = "2x^3 - 3x^2"  # f(x) = 2x^3 - 3x^2
    p = parse_term(term)
    d = derivative(p)
    a = antiderivative(d)
    r = roots(p)
    cp = critical_points(p)
    ip = inflection_points(p)
    sym = symmetry(p)
    m, b = tangent_line(p, 2.0)

    sym_text = {"even": "gerade", "odd": "ungerade", "none": "keine"}[sym]

    return [
        Exercise(
            thema="nullstellen",
            funktion=term,
            frage=f"Bestimme die Nullstellen von f(x) = {to_string(p)}. "
                  "Antwort als Punktliste, z. B. (-1|0), (2|0).",
            expected=_fmt_points([(x, 0.0) for x in r]),
            loesungsweg=f"f(x) = {to_string(p)} = 0 setzen. "
                        f"x^2(2x - 3) = 0 -> x = 0 (doppelte Nullstelle, zählt einmal) "
                        f"und x = 3/2. "
                        f"Nullstellen: {_fmt_points([(x, 0.0) for x in r])}.",
        ),
        Exercise(
            thema="ableiten",
            funktion=term,
            frage=f"Bilde die 1. Ableitung von f(x) = {to_string(p)}. "
                  "Antwort als Term in x, z. B. 3x^2 - 2x.",
            expected=to_string(d),
            loesungsweg=f"f'(x) = {to_string(d)} (Potenzregel gliedweise: "
                        "(2x^3)' = 6x^2, (-3x^2)' = -6x).",
        ),
        Exercise(
            thema="integrieren",
            funktion=to_string(d),
            frage=f"Bestimme eine Stammfunktion von f(x) = {to_string(d)} "
                  "(C = 0). Antwort als Term in x.",
            expected=to_string(a),
            loesungsweg=f"F(x) = {to_string(a)} mit F'(x) = {to_string(d)} "
                        "(Exponent erhöhen, durch neuen Exponenten teilen).",
        ),
        Exercise(
            thema="symmetrie",
            funktion=term,
            frage=f"Untersuche f(x) = {to_string(p)} auf Symmetrie. "
                  "Antworte mit 'gerade', 'ungerade' oder 'keine'.",
            expected=sym_text,
            loesungsweg=f"f(-x) = {to_string(parse_term(term.replace('x', '(-x)')))}. "
                        f"Weder f(-x) = f(x) noch f(-x) = -f(x) -> keine Symmetrie.",
        ),
        Exercise(
            thema="extrempunkte",
            funktion=term,
            frage=f"Bestimme die Extrempunkte von f(x) = {to_string(p)}. "
                  "Antwort als Punktliste, z. B. (0|0), (1|-2).",
            expected=_fmt_points([(x, y) for x, y, _ in cp]),
            loesungsweg=f"f'(x) = {to_string(d)} = 0 -> x = 0 oder x = 1. "
                        f"Vorzeichenwechsel prüfen -> Extrempunkte: "
                        f"{', '.join(f'{art} ({x:.6g}|{y:.6g})' for x, y, art in cp)}.",
        ),
        Exercise(
            thema="wendepunkte",
            funktion=term,
            frage=f"Bestimme die Wendepunkte von f(x) = {to_string(p)}. "
                  "Antwort als Punktliste, z. B. (0,5|1).",
            expected=_fmt_points(ip),
            loesungsweg=f"f''(x) = {to_string(derivative(d))} = 0 -> x = 1/2. "
                        f"Vorzeichenwechsel -> Wendepunkt {_fmt_points(ip)}.",
        ),
        Exercise(
            thema="tangente",
            funktion=term,
            frage=f"Bestimme die Tangente an f(x) = {to_string(p)} an der Stelle x = 2. "
                  "Antwort als Geradengleichung, z. B. y = 4x - 4.",
            expected=f"y = {m:.6g}x + {b:.6g}".replace("+ -", "- "),
            loesungsweg=f"m = f'(2) = {m:.6g}, y0 = f(2) = 4. "
                        f"b = y0 - m*2 = {b:.6g}. "
                        f"Tangente: y = {m:.6g}x + {b:.6g}.",
        ),
    ]


_SYSTEM = (
    "ROLLE: Du bist ein freundlicher Mathe-Nachhilfelehrer für Schüler (Sekundarstufe). "
    "Antworte ausschließlich auf Deutsch, direkt und ermutigend. "
    "REGELN: Antworte NUR auf die unten stehende konkrete Aufgabe. Stelle keine "
    "Rückfragen, begrüße nicht, liste keine Themen auf, wiederhole die Aufgabe nicht. "
    "Beginne sofort mit der Antwort."
)


def build_feedback_prompt(exercise: Exercise, user_answer: str, correct: bool) -> str:
    """Prompt für den KI-Lehrer: Bewertung + Begründung + Rechenweg bei Fehlern."""
    if correct:
        return (
            f"{_SYSTEM}\n\n"
            f"AUFGABE ({exercise.thema}): {exercise.frage}\n"
            f"ANTWORT DES SCHÜLERS: {user_answer}\n"
            f"BEWERTUNG: RICHTIG.\n\n"
            "Bestätige kurz (maximal 3 Sätze), warum die Antwort stimmt."
        )
    return (
        f"{_SYSTEM}\n\n"
        f"AUFGABE ({exercise.thema}): {exercise.frage}\n"
        f"ANTWORT DES SCHÜLERS: {user_answer}\n"
        f"BEWERTUNG: FALSCH.\n"
        f"KORREKTE LÖSUNG MIT RECHENWEG: {exercise.loesungsweg}\n\n"
        "Erkläre zuerst kurz, was falsch war, dann den vollständigen Rechenweg "
        "Schritt für Schritt. Sei ermutigend, nicht belehrend."
    )
