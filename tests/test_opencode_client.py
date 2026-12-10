"""TDD-Tests für app/tutor/opencode_client.py (JSON-Stream-Parsing, ohne echten CLI-Aufruf)."""

import pytest

from app.tutor.opencode_client import extract_text_from_stream, build_command


def test_extract_text_simple():
    stream = '{"type":"text","text":"Hallo"}\n{"type":"text","text":" Welt"}\n'
    assert extract_text_from_stream(stream) == "Hallo Welt"


def test_extract_text_nested_part_text():
    # opencode v2.3.2: Text verschachtelt in part.text
    stream = '{"type":"text","part":{"type":"text","text":"OK"}}\n'
    assert extract_text_from_stream(stream) == "OK"


def test_extract_text_ignores_other_events():
    stream = (
        '{"type":"step_start","part":{}}\n'
        '{"type":"text","text":"42"}\n'
        '{"type":"step_finish","part":{}}\n'
    )
    assert extract_text_from_stream(stream) == "42"


def test_extract_text_empty():
    assert extract_text_from_stream("") == ""
    assert extract_text_from_stream("keine json zeile\n") == ""


def test_extract_text_error_event_raises():
    stream = '{"type":"error","error":{"message":"kaputt"}}\n'
    with pytest.raises(RuntimeError, match="kaputt"):
        extract_text_from_stream(stream)


def test_build_command_contains_flags():
    cmd = build_command("Antworte nur mit: OK")  # Prompt geht per stdin, nicht als Arg
    assert cmd[0].startswith("opencode")  # opencode oder opencode.cmd (Windows)
    assert "run" in cmd
    assert "--auto" in cmd
    assert "--format" in cmd
    assert "json" in cmd
    assert "Antworte nur mit: OK" not in cmd


def test_ask_timeout_raises_opencode_error():
    """Timeout muss sauber als OpencodeError gemeldet werden (nicht roher TimeoutExpired)."""
    import subprocess
    from unittest.mock import patch
    from app.tutor.opencode_client import ask, OpencodeError
    with patch("app.tutor.opencode_client.subprocess.run",
               side_effect=subprocess.TimeoutExpired(cmd=["opencode"], timeout=1)):
        with pytest.raises(OpencodeError, match="Timeout"):
            ask("test", timeout=1)
