"""Tests für app/tutor/opencode_client.py — ohne echten opencode-Aufruf (subprocess wird gemockt)."""

from unittest import mock

import pytest

from app.tutor.opencode_client import OpenCodeError, ask

_FAKE_JSON = (
    '{"type":"step_start","sessionID":"s1","part":{}}\n'
    '{"type":"text","sessionID":"s1","part":{"type":"text","text":"Hallo "}}\n'
    '{"type":"text","sessionID":"s1","part":{"type":"text","text":"Schueler!"}}\n'
    '{"type":"step_finish","sessionID":"s1","part":{}}\n'
)


def _run_mock(stdout=_FAKE_JSON, rc=0, stderr=""):
    return mock.Mock(returncode=rc, stdout=stdout, stderr=stderr)


def test_ask_returns_text_and_session():
    with mock.patch(
        "app.tutor.opencode_client.subprocess.run", return_value=_run_mock()
    ) as m:
        answer, sid = ask("Frage?", session_id="s1")
    assert answer == "Hallo \nSchueler!"
    assert sid == "s1"
    # Prompt ist base64-kodiert im PowerShell-Kommando enthalten
    cmd = m.call_args[0][0]
    assert cmd[0] == "powershell"
    assert "--session s1" in cmd[-1]


def test_ask_generates_session_id():
    with mock.patch(
        "app.tutor.opencode_client.subprocess.run", return_value=_run_mock()
    ):
        _, sid = ask("Frage?")
    assert sid.startswith("ses_")


def test_ask_nonzero_rc_raises():
    with mock.patch(
        "app.tutor.opencode_client.subprocess.run",
        return_value=_run_mock(rc=1, stderr="kaputt"),
    ), pytest.raises(OpenCodeError):
        ask("Frage?", session_id="s1")


def test_ask_timeout_raises():
    import subprocess

    with mock.patch(
        "app.tutor.opencode_client.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd="opencode", timeout=1),
    ), pytest.raises(OpenCodeError):
        ask("Frage?", session_id="s1", timeout=1)


def test_ask_empty_output_raises():
    with mock.patch(
        "app.tutor.opencode_client.subprocess.run",
        return_value=_run_mock(stdout='{"type":"step_start"}\n'),
    ), pytest.raises(OpenCodeError):
        ask("Frage?", session_id="s1")


def test_ask_stdout_none_raises_opencodeerror():
    """REGEL 30: proc.stdout=None (text=True mit kaputter Pipe) darf nicht
    AttributeError werfen, sondern OpenCodeError — sonst 'NoneType ... splitlines'."""
    with mock.patch(
        "app.tutor.opencode_client.subprocess.run", return_value=_run_mock(stdout=None)
    ), pytest.raises(OpenCodeError, match="keine Text-Antwort"):
        ask("Frage?", session_id="s1")
