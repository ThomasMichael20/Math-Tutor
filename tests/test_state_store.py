"""TDD-Tests für app/state_store.py: App-Zustand speichern + laden (JSON)."""

import json
from pathlib import Path

from app.state_store import StateStore


def _make_store(tmp_path: Path) -> StateStore:
    return StateStore(tmp_path / "state.json")


def test_default_state_ist_leer(tmp_path):
    s = _make_store(tmp_path)
    st = s.load()
    # Frisch installiert: Chat-Sektion enthält die Seed-Beispielchats
    assert st["plotter"] == s.default_state()["plotter"]
    assert st["exercise"] == s.default_state()["exercise"]
    assert st["window"] == s.default_state()["window"]
    assert len(st["chat"]["chats"]) == 4
    assert st["chat"]["active_chat_id"] == st["chat"]["chats"][0]["id"]


def test_save_load_roundtrip(tmp_path):
    s = _make_store(tmp_path)
    st = s.default_state()
    st["plotter"]["term"] = "x^3 - 3x"
    st["plotter"]["powers"] = True
    st["plotter"]["zoom"] = 150
    st["chat"]["chats"] = [
        {
            "id": "c1",
            "title": "Test",
            "history": [
                {"role": "user", "text": "Hallo"},
                {"role": "assistant", "text": "Hi!"},
            ],
        }
    ]
    st["chat"]["active_chat_id"] = "c1"
    st["chat"]["seeds_loaded"] = True  # wie nach erstem Start mit Seeds
    st["exercise"]["current_id"] = "A1-1"
    st["exercise"]["solved"] = ["A1-1", "A2-3"]
    st["window"]["tab"] = 2
    s.save(st)

    s2 = _make_store(tmp_path)
    loaded = s2.load()
    assert loaded["plotter"]["term"] == "x^3 - 3x"
    assert loaded["plotter"]["powers"] is True
    assert loaded["plotter"]["zoom"] == 150
    assert loaded["chat"]["chats"][0]["history"][0]["text"] == "Hallo"
    assert loaded["chat"]["active_chat_id"] == "c1"
    assert loaded["chat"]["seeds_loaded"] is True  # Marker bleibt, Seeds nicht doppelt
    assert loaded["exercise"]["current_id"] == "A1-1"
    assert set(loaded["exercise"]["solved"]) == {"A1-1", "A2-3"}
    assert loaded["window"]["tab"] == 2


def test_load_kaputte_datei_gibt_default(tmp_path):
    p = tmp_path / "state.json"
    p.write_text("{kaputt", encoding="utf-8")
    s = _make_store(tmp_path)
    loaded = s.load()
    # Bei kaputter Datei: Default-Struktur, Chat-Sektion mit Seed-Chats
    assert loaded["plotter"] == s.default_state()["plotter"]
    assert len(loaded["chat"]["chats"]) == 4


def test_update_merged_und_speichert(tmp_path):
    s = _make_store(tmp_path)
    s.update("plotter", {"term": "x^2", "powers": True})
    s2 = _make_store(tmp_path)
    assert s2.load()["plotter"]["term"] == "x^2"
    assert s2.load()["plotter"]["powers"] is True
    # andere Sektionen bleiben Default (außer chat = Seed-Chats bei frischer Datei)
    assert s2.load()["plotter"]["term"] == "x^2"
    assert len(s2.load()["chat"]["chats"]) == 4  # Seed bei Neuinstallation


def test_datei_ist_valides_json(tmp_path):
    s = _make_store(tmp_path)
    s.update("window", {"tab": 1})
    data = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    assert data["window"]["tab"] == 1
