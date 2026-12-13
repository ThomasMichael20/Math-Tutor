"""KI-Nachhilfelehrer: Bewertung + Feedback via OpenCode."""

from __future__ import annotations

from dataclasses import dataclass

from app.tutor.answer_check import answers_match
from app.tutor.exercise import Exercise, build_feedback_prompt, generate_exercises
from app.tutor.opencode_client import OpenCodeError, ask


@dataclass(frozen=True)
class Feedback:
    correct: bool
    message: str


class Tutor:
    """Verwaltet Übungen, prüft Antworten, holt KI-Feedback."""

    def __init__(self):
        self._exercises = generate_exercises()
        self._by_theme = {e.thema: e for e in self._exercises}

    def get_exercise(self, thema: str) -> Exercise:
        return self._by_theme[thema]

    def all_exercises(self) -> list[Exercise]:
        return list(self._exercises)

    def check(self, exercise: Exercise, user_answer: str) -> Feedback:
        """Prüft Antwort mathematisch; bei Fehler holt KI-Feedback, sonst kurze Bestätigung."""
        correct = answers_match(user_answer, exercise.expected)
        if correct:
            prompt = build_feedback_prompt(exercise, user_answer, correct=True)
            try:
                msg = ask(prompt)[0]
            except OpenCodeError:
                msg = "Richtig! (KI-Feedback nicht verfügbar)"
        else:
            prompt = build_feedback_prompt(exercise, user_answer, correct=False)
            try:
                msg = ask(prompt)[0]
            except OpenCodeError:
                msg = f"Falsch. Richtige Antwort: {exercise.expected}\nRechenweg: {exercise.loesungsweg}"
        return Feedback(correct=correct, message=msg)


# Singleton für einfachen Zugriff
_tutor_instance: Tutor | None = None


def get_tutor() -> Tutor:
    global _tutor_instance
    if _tutor_instance is None:
        _tutor_instance = Tutor()
    return _tutor_instance
