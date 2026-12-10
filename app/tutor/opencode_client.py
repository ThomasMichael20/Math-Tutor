"""OpenCode-Client: KI-Nachhilfelehrer über `opencode run` als Unterprozess.

Weg B (siehe docs/opencode_schnittstelle.md): `opencode run --auto --format json`
liefert einen JSON-Event-Stream auf stdout; Text-Events tragen den Antworttext.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from typing import List

_TIMEOUT_SECONDS = 240  # erstes Modell-Laden kann ~2 Min dauern


class OpencodeError(RuntimeError):
    """Fehler beim OpenCode-Aufruf (Timeout, CLI-Fehler, leere Antwort)."""


def build_command(prompt: str) -> List[str]:
    """CLI-Befehl für einen einmaligen OpenCode-Aufruf (Windows: opencode.cmd).

    Der Prompt wird per stdin übergeben (kein @-Datei-Support in v2.3.2,
    Argumentlänge auf Windows begrenzt).
    """
    return ["opencode.cmd" if sys.platform == "win32" else "opencode",
            "run", "--auto", "--format", "json"]


def extract_text_from_stream(stream: str) -> str:
    """Extrahiert den Antworttext aus dem JSON-Event-Stream.

    Raises OpencodeError bei einem error-Event.
    """
    parts: List[str] = []
    for line in stream.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        etype = event.get("type")
        if etype == "text":
            # Text liegt entweder direkt im Event oder verschachtelt in part.text
            text = event.get("text") or event.get("part", {}).get("text", "")
            if text:
                parts.append(text)
        elif etype == "error":
            msg = event.get("error", {})
            if isinstance(msg, dict):
                msg = msg.get("message", str(msg))
            raise OpencodeError(f"OpenCode-Fehler: {msg}")
    return "".join(parts).strip()


def ask(prompt: str, timeout: int = _TIMEOUT_SECONDS) -> str:
    """Fragt OpenCode einmalig und gibt den Antworttext zurück.

    Raises OpencodeError bei Timeout, Fehler-Exit oder leerer Antwort.
    """
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    try:
        proc = subprocess.run(
            build_command(prompt),
            input=prompt,
            capture_output=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
    except subprocess.TimeoutExpired as e:
        raise OpencodeError(
            f"OpenCode-CLI Timeout nach {timeout}s (erstes Modell-Laden kann lange dauern)"
        ) from e
    if proc.returncode != 0:
        raise OpencodeError(
            f"OpenCode-CLI Exit {proc.returncode}: {proc.stderr.strip()[:500]}"
        )
    answer = extract_text_from_stream(proc.stdout)
    if not answer:
        raise OpencodeError("OpenCode lieferte keine Text-Antwort.")
    return answer
