"""Aufgaben-Datenbank für NRW-Abitur-Themen (JSON-basiert).

Lädt data/exercises.json, validiert Struktur, bietet Filter nach
Inhaltsfeld, Thema, Stufe, Schwierigkeit.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class DBExercise:
    """Eine Aufgabe aus der Datenbank (erweitert um Metadaten)."""

    id: str
    inhaltsfeld: str  # "A", "G", "S"
    inhaltsfeld_name: str  # "Funktionen und Analysis", ...
    thema_id: str  # "A1", "A2", ...
    thema_name: str  # "Ganzrationale Funktionen (EF)", ...
    aufgabe_id: str  # "A1-1", "A2-3", ...
    thema: str  # Anzeigename der Aufgabe: "Nullstellen ganzrationaler Funktionen"
    funktion: str  # Funktionsterm (kann leer sein bei Geometrie/Stochastik)
    frage: str
    expected: str
    loesungsweg: str
    stufen: list[str]  # ["EF"], ["QP", "LK"], ...
    schwierigkeit: str  # "leicht", "mittel", "schwer"
    quelle: str  # Quellenvermerk


class ExerciseDB:
    """Lädt und verwaltet die Aufgaben-Datenbank."""

    def __init__(self, path: str | Path | None = None):
        if path is None:
            # PyInstaller-EXE: Daten liegen im _MEIPASS-Bundle, sonst neben app/
            if getattr(sys, "frozen", False):
                base = Path(sys._MEIPASS)  # type: ignore[attr-defined]
            else:
                base = (
                    Path(__file__).resolve().parents[2]
                )  # Projekt-Root (app/tutor -> app -> root)
            path = base / "data" / "exercises.json"
        self._path = Path(path)
        self._data: dict[str, Any] = {}
        self._exercises: list[DBExercise] = []
        self._load()

    def _load(self) -> None:
        with self._path.open("r", encoding="utf-8") as f:
            self._data = json.load(f)

        # Validierung der Top-Level-Struktur
        if "inhaltsfelder" not in self._data:
            raise ValueError("JSON muss 'inhaltsfelder' enthalten")

        for infeld in self._data["inhaltsfelder"]:
            self._validate_inhaltsfeld(infeld)

        # Alle Aufgaben flach ablegen
        self._exercises = []
        for infeld in self._data["inhaltsfelder"]:
            for thema in infeld["themen"]:
                for aufg in thema["aufgaben"]:
                    self._exercises.append(
                        DBExercise(
                            id=aufg["id"],
                            inhaltsfeld=infeld["id"],
                            inhaltsfeld_name=infeld["name"],
                            thema_id=thema["id"],
                            thema_name=thema["name"],
                            aufgabe_id=aufg["id"],
                            thema=aufg["thema"],
                            funktion=aufg["funktion"],
                            frage=aufg["frage"],
                            expected=aufg["expected"],
                            loesungsweg=aufg["loesungsweg"],
                            stufen=list(aufg["stufen"]),
                            schwierigkeit=aufg["schwierigkeit"],
                            quelle=aufg["quelle"],
                        )
                    )

    def _validate_inhaltsfeld(self, infeld: dict) -> None:
        required = {"id", "name", "themen"}
        if not required <= infeld.keys():
            missing = required - infeld.keys()
            raise ValueError(f"Inhaltsfeld fehlt Keys: {missing}")

        for thema in infeld["themen"]:
            self._validate_thema(thema)

    def _validate_thema(self, thema: dict) -> None:
        required = {"id", "name", "stufen", "aufgaben"}
        if not required <= thema.keys():
            missing = required - thema.keys()
            raise ValueError(f"Thema {thema.get('id', '?')} fehlt Keys: {missing}")

        for aufg in thema["aufgaben"]:
            self._validate_aufgabe(aufg)

    def _validate_aufgabe(self, aufg: dict) -> None:
        required = {
            "id",
            "thema",
            "funktion",
            "frage",
            "expected",
            "loesungsweg",
            "stufen",
            "schwierigkeit",
            "quelle",
        }
        if not required <= aufg.keys():
            missing = required - aufg.keys()
            raise ValueError(f"Aufgabe {aufg.get('id', '?')} fehlt Keys: {missing}")

        if aufg["schwierigkeit"] not in {"leicht", "mittel", "schwer"}:
            raise ValueError(
                f"Aufgabe {aufg['id']}: unbekannte Schwierigkeit {aufg['schwierigkeit']}"
            )

    # --- Abfragen ---

    def all(self) -> list[DBExercise]:
        return list(self._exercises)

    def by_inhaltsfeld(self, infeld_id: str) -> list[DBExercise]:
        return [e for e in self._exercises if e.inhaltsfeld == infeld_id]

    def by_thema(self, thema_id: str) -> list[DBExercise]:
        return [e for e in self._exercises if e.thema_id == thema_id]

    def by_stufe(self, stufe: str) -> list[DBExercise]:
        return [e for e in self._exercises if stufe in e.stufen]

    def by_schwierigkeit(self, schw: str) -> list[DBExercise]:
        return [e for e in self._exercises if e.schwierigkeit == schw]

    def filter(
        self,
        *,
        inhaltsfeld: str | None = None,
        thema: str | None = None,
        stufe: str | None = None,
        schwierigkeit: str | None = None,
    ) -> list[DBExercise]:
        res = self._exercises
        if inhaltsfeld:
            res = [e for e in res if e.inhaltsfeld == inhaltsfeld]
        if thema:
            res = [e for e in res if e.thema_id == thema]
        if stufe:
            res = [e for e in res if stufe in e.stufen]
        if schwierigkeit:
            res = [e for e in res if e.schwierigkeit == schwierigkeit]
        return res

    def get(self, aufgabe_id: str) -> DBExercise | None:
        for e in self._exercises:
            if e.aufgabe_id == aufgabe_id:
                return e
        return None

    # --- Metadaten für UI ---

    def inhaltsfelder(self) -> list[dict]:
        """Liste für ComboBox: [{id, name, count}, ...]"""
        out = []
        for infeld in self._data["inhaltsfelder"]:
            count = len(self.by_inhaltsfeld(infeld["id"]))
            out.append({"id": infeld["id"], "name": infeld["name"], "count": count})
        return out

    def themen_fuer_inhaltsfeld(self, infeld_id: str) -> list[dict]:
        """Themen eines Inhaltsfelds: [{id, name, count}, ...]"""
        out = []
        for thema in self._data["inhaltsfelder"]:
            if thema["id"] == infeld_id:
                for t in thema["themen"]:
                    count = len(self.by_thema(t["id"]))
                    out.append({"id": t["id"], "name": t["name"], "count": count})
        return out

    def schwierigkeiten(self) -> list[str]:
        return ["leicht", "mittel", "schwer"]

    def stufen(self) -> list[str]:
        return ["EF", "QP", "LK"]


# Singleton
_db_instance: ExerciseDB | None = None


def get_db() -> ExerciseDB:
    global _db_instance
    if _db_instance is None:
        _db_instance = ExerciseDB()
    return _db_instance
