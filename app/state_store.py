"""Persistenz für App-Zustand: JSON-Datei unter %APPDATA%\\Mathe-Tutor (EXE-kompatibel).

Speichert: Plotter-Einstellungen (Term, Checkboxen, Zoom), Übungs-Tab
(gewählte Aufgabe, gelöste IDs, Filter), Chats (Liste + aktiver Chat), Fenster (Größe, aktiver Tab).
"""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path
from typing import Any


def default_state_path() -> Path:
    """Pfad zur State-Datei — in der PyInstaller-EXE unter %APPDATA%, sonst Projektordner."""
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("APPDATA", Path.home())) / "Mathe-Tutor"
    else:
        base = Path(__file__).resolve().parent.parent / ".state"
    base.mkdir(parents=True, exist_ok=True)
    return base / "state.json"


def _data_dir() -> Path:
    """Projekt-root/data — in der PyInstaller-EXE im _MEIPASS-Bundle."""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "data"  # type: ignore[attr-defined]
    return Path(__file__).resolve().parents[1] / "data"


def load_seed_chats() -> list[dict[str, Any]]:
    """Beispiel-Chats für die Neuinstallation (data/seed_chats.json).

    Jeder Chat: {"id", "title", "history": [{"role", "text"}, ...]}.
    """
    path = _data_dir() / "seed_chats.json"
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("seed_chats.json muss eine Liste sein")
    return data


class StateStore:
    """Lädt/speichert den App-Zustand als JSON."""

    def __init__(self, path: str | Path | None = None):
        if path is not None:
            self._path = Path(path)
            self._path.parent.mkdir(parents=True, exist_ok=True)
        else:
            self._path = default_state_path()

    def default_state(self) -> dict[str, Any]:
        return {
            "plotter": {
                "term": "x^3 - 3x",
                "func": True,
                "deriv": True,
                "anti": True,
                "roots": True,
                "extrem": True,
                "infl": True,
                "tangent": False,
                "tangent_x": "0",
                "powers": False,
                "zoom": 100,
            },
            "exercise": {
                "current_id": None,
                "solved": [],
                "filter_diff": "Alle",
                "filter_stufe": "Alle Stufen",
            },
            "chat": {"chats": [], "active_chat_id": None, "seeds_loaded": False},
            "window": {"width": 1200, "height": 800, "tab": 0},
        }

    def load(self) -> dict[str, Any]:
        """Lädt den Zustand; bei fehlender/korrupter Datei Default.

        Migration: alte state.json mit chat.history (einzelner Verlauf) wird in
        einen Chat migriert. Leere Chat-Liste (frische Installation) wird mit
        den Seed-Beispielchats aus data/seed_chats.json gefüllt.
        """
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            state = self.default_state()
            state["chat"] = self._seed_chat_section()
            state["chat"]["seeds_loaded"] = True
            return state
        if not isinstance(data, dict):
            state = self.default_state()
            state["chat"] = self._seed_chat_section()
            state["chat"]["seeds_loaded"] = True
            return state
        # Default mit gespeicherten Werten mergen (neuere Keys fehlen in alten Dateien)
        state = self.default_state()
        for section, values in data.items():
            if section in state and isinstance(values, dict):
                state[section].update(values)
        # Alt-Key chat.history aus der geladenen Datei entfernen, bevor Migration prüft
        chat_raw = data.get("chat", {})
        chat = state["chat"]
        # Altformat chat.history -> ein Chat migrieren
        if (
            isinstance(chat_raw, dict)
            and "history" in chat_raw
            and not chat.get("chats")
        ):
            old = chat_raw["history"]
            if old:
                chat["chats"] = [
                    {
                        "id": "chat-1",
                        "title": self._title_from_history(old),
                        "history": old,
                    }
                ]
                chat["active_chat_id"] = "chat-1"
            chat.pop("history", None)  # Alt-Key nicht mitführen
        # seeds_loaded explizit setzen, wenn Datei das noch nicht hatte (Alt-State)
        if isinstance(chat_raw, dict) and "seeds_loaded" not in chat_raw:
            chat["seeds_loaded"] = False
        # Seed-Beispielchats laden: bei frischer Installation UND einmalig bei
        # bestehenden Installationen (Marker seeds_loaded fehlt in alten Dateien).
        # Bereits vorhandene Chats bleiben vorne, die 4 Beispiele werden angehängt.
        # Gelöschte Seed-Chats kommen nicht wieder (Marker ist dann gesetzt).
        if not chat.get("seeds_loaded"):
            seed = self._seed_chat_section()
            existing_ids = {c.get("id") for c in chat.get("chats", [])}
            for sc in seed["chats"]:
                if sc["id"] not in existing_ids:
                    chat.setdefault("chats", []).append(sc)
            if not chat.get("active_chat_id") and chat.get("chats"):
                chat["active_chat_id"] = chat["chats"][0]["id"]
            elif not chat.get("chats"):
                chat["active_chat_id"] = seed["active_chat_id"]
            chat["seeds_loaded"] = True
        return state

    @staticmethod
    def _seed_chat_section() -> dict[str, Any]:
        """Chat-Sektion mit den 4 Seed-Beispielen; erster Chat aktiv."""
        chats = copy.deepcopy(load_seed_chats())
        return {
            "chats": chats,
            "active_chat_id": chats[0]["id"] if chats else None,
            "seeds_loaded": True,
        }

    @staticmethod
    def _title_from_history(history: list) -> str:
        """Titel aus der ersten User-Nachricht (gekürzt)."""
        for t in history:
            if t.get("role") == "user" and t.get("text"):
                text = t["text"].strip().replace("\n", " ")
                return text[:40] + ("…" if len(text) > 40 else "")
        return "Chat 1"

    def save(self, state: dict[str, Any]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        tmp.replace(
            self._path
        )  # atomar, damit keine halb geschriebene Datei gelesen wird

    def update(self, section: str, values: dict[str, Any]) -> dict[str, Any]:
        """Merged values in eine Sektion und speichert sofort."""
        state = self.load()
        if section not in state:
            state[section] = {}
        state[section].update(values)
        self.save(state)
        return state


# Singleton (wie get_db()/get_tutor())
_store: StateStore | None = None


def get_state() -> StateStore:
    global _store
    if _store is None:
        _store = StateStore()
    return _store
