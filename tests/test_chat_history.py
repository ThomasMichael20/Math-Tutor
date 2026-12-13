"""TDD: Chat-Historie links (Liste aller Chats) + Seed-Beispielchats bei Neuinstallation.

Anforderungen:
- Frisch installiert: 4 Beispiel-Chats aus data/seed_chats.json stehen als Verlauf drin.
- Links: Liste aller Chats, selektieren lädt den Verlauf; neuer Chat; Chat löschen.
- Alte state.json mit chat.history wird migriert (nichts geht verloren).
- Alles persistiert (Neustart stellt Chats + aktiven Chat wieder her).
"""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import app.state_store as ss
from app.gui.chat_widget import ChatWidget
from app.state_store import StateStore, load_seed_chats

_app = QApplication.instance() or QApplication([])


@pytest.fixture
def store(tmp_path: Path, monkeypatch):
    s = StateStore(tmp_path / "state.json")
    monkeypatch.setattr(ss, "_store", s)
    import app.gui.chat_widget as cw

    monkeypatch.setattr(cw, "get_state", lambda: s)
    return s


# --- Seed-Daten ---


def test_seed_chats_hat_vier_beispiele_mit_frage_und_antwort():
    seed = load_seed_chats()
    assert len(seed) == 4
    for chat in seed:
        assert chat["id"] and chat["title"]
        roles = [t["role"] for t in chat["history"]]
        assert roles[0] == "user" and roles[1] == "assistant"
        assert (
            len(chat["history"][1]["text"]) > 200
        )  # echte Antwort, nicht nur Platzhalter


def test_seed_chats_haben_die_vorgegebenen_themen_und_fragen():
    """Die 4 Beispiel-Chats tragen die vorgegebenen Themen/Fragen (Vinted = Bonus)."""
    seed = load_seed_chats()
    fragen = [c["history"][0]["text"] for c in seed]
    assert any(
        "Handy-Tarifen und Datenvolumen" in f and "Extremwertaufgaben" in f
        for f in fragen
    )
    assert any("Getränkedosen und Vinted-Paketen" in f for f in fragen)
    assert any("Roller- oder Autofahren" in f and "Spritverbrauch" in f for f in fragen)
    assert any(
        "Vinted oder Flohmarkt" in f and "Preis-Absatz-Funktion" in f for f in fragen
    )


# --- Fresh install ---


def test_fresh_install_zeigt_vier_seed_chats(store):
    w = ChatWidget()
    assert len(w._chats) == 4
    assert w.chat_list.count() == 4
    # erster Seed-Chat ist aktiv und zeigt Frage + Antwort
    hist = w._active_history()
    assert hist[0]["role"] == "user"
    assert hist[1]["role"] == "assistant"
    assert len(hist) == 2


# --- Migration alter state.json ---


def test_alte_history_wird_migriert(store, tmp_path):
    # Alte state.json direkt auf Platte schreiben (mit chat.history, ohne chats/seeds_loaded)
    import json

    p = tmp_path / "state.json"
    p.write_text(
        json.dumps(
            {
                "plotter": {"term": "x^2"},
                "chat": {
                    "history": [
                        {"role": "user", "text": "Alte Frage"},
                        {"role": "assistant", "text": "Alte Antwort"},
                    ]
                },
                "window": {"width": 1000, "height": 700, "tab": 2},
            }
        ),
        encoding="utf-8",
    )
    w = ChatWidget()
    # alter Chat bleibt vorne, die 4 Seed-Beispiele werden angehängt
    assert len(w._chats) == 5
    assert w._chats[0]["history"][0]["text"] == "Alte Frage"
    assert w.chat_list.count() == 5
    assert [c["id"] for c in w._chats[1:]] == ["seed-1", "seed-2", "seed-3", "seed-4"]
    # und: Beim nächsten Speichern ist der Alt-Key history weg und seeds_loaded gesetzt
    store.update("window", {"tab": 0})
    data = json.loads(p.read_text(encoding="utf-8"))
    assert "history" not in data["chat"]
    assert data["chat"]["seeds_loaded"] is True
    assert data["chat"]["chats"][0]["history"][0]["text"] == "Alte Frage"


def test_bestehende_installation_bekommt_seeds_einmalig(store, tmp_path):
    """State mit eigenen Chats (ohne seeds_loaded): 4 Seed-Chats werden angehängt, einmalig."""
    import json

    p = tmp_path / "state.json"
    p.write_text(
        json.dumps(
            {
                "chat": {
                    "chats": [
                        {
                            "id": "mein-chat",
                            "title": "Mein Chat",
                            "history": [{"role": "user", "text": "Hallo"}],
                        }
                    ],
                    "active_chat_id": "mein-chat",
                },
            }
        ),
        encoding="utf-8",
    )
    w = ChatWidget()
    assert len(w._chats) == 5  # eigener Chat + 4 Seeds
    assert w._chats[0]["id"] == "mein-chat"
    assert w._active_chat_id == "mein-chat"
    # Neustart: Seeds kommen NICHT doppelt
    w2 = ChatWidget()
    assert len(w2._chats) == 5
    ids = [c["id"] for c in w2._chats]
    assert len(ids) == len(set(ids))


def test_geloeschte_seed_chats_kommen_nicht_wieder(store, tmp_path):
    """Hat der User einen Seed-Chat gelöscht (seeds_loaded=true), taucht er nicht erneut auf."""
    import json

    p = tmp_path / "state.json"
    seed = load_seed_chats()
    p.write_text(
        json.dumps(
            {
                "chat": {
                    "chats": [c for c in seed if c["id"] != "seed-2"],
                    "active_chat_id": "seed-1",
                    "seeds_loaded": True,
                },
            }
        ),
        encoding="utf-8",
    )
    w = ChatWidget()
    assert len(w._chats) == 3
    assert all(c["id"] != "seed-2" for c in w._chats)
    # Neustart: seed-2 bleibt weg
    w2 = ChatWidget()
    assert len(w2._chats) == 3
    assert all(c["id"] != "seed-2" for c in w2._chats)


# --- Neuer Chat / Wechsel / Löschen ---


def test_neuer_chat_legt_leeren_chat_an_und_aktiviert_ihn(store):
    w = ChatWidget()
    w.btn_new_chat.click()
    assert len(w._chats) == 5
    assert w._active_chat_id == w._chats[-1]["id"]
    # WICHTIG: neuer Chat muss LEER sein — kein vorbefüllter Prompt/Quick-Frage
    assert w._active_history() == []
    assert w.chat_list.count() == 5
    # Eingabefeld leer, nur Placeholder
    assert w.txt_input.text() == ""


def test_wechsel_in_liste_laedt_anderen_verlauf(store):
    w = ChatWidget()
    first_id = w._chats[0]["id"]
    w._select_chat(w._chats[1]["id"])
    assert w._active_chat_id == w._chats[1]["id"]
    assert w.chat_list.currentRow() == 1
    # zurück
    w._select_chat(first_id)
    assert w._active_history()[0]["text"] == w._chats[0]["history"][0]["text"]


def test_chat_loeschen(store):
    w = ChatWidget()
    assert len(w._chats) == 4
    victim = w._chats[0]["id"]
    w._delete_chat(victim)
    assert len(w._chats) == 3
    assert all(c["id"] != victim for c in w._chats)
    assert w.chat_list.count() == 3
    assert w._active_chat_id in {c["id"] for c in w._chats}


def test_letzten_chat_loeschen_legt_neuen_leeren_an(store):
    w = ChatWidget()
    for c in list(w._chats):
        w._delete_chat(c["id"])
    assert len(w._chats) == 1  # immer mindestens ein Chat
    assert w.chat_list.count() == 1


# --- Persistenz ---


def test_chats_und_aktiver_chat_werden_persistiert(store):
    w = ChatWidget()
    w._select_chat(w._chats[2]["id"])
    w.btn_new_chat.click()
    w._append_user("Hallo KI")
    # "Neustart"
    w2 = ChatWidget()
    assert len(w2._chats) == 5
    assert w2._active_chat_id == w._chats[-1]["id"]
    assert w2._active_history()[-1]["text"] == "Hallo KI"
    assert w2.chat_list.count() == 5
