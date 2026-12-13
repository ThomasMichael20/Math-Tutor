"""OpenCode-Client: ruft `opencode run` als Unterprozess auf (Weg B, siehe docs/opencode_schnittstelle.md).

Warum Unterprozess und nicht HTTP-Server: `opencode` ist hier als PowerShell-Shim
(C:\\Users\\<user>\\AppData\\Roaming\\npm\\opencode.ps1) installiert; CreateProcess kann
.ps1 nicht direkt starten (lokal verifiziert: FileNotFoundError). Der Aufruf läuft
daher über `powershell -NoProfile -Command`, der Prompt wird Base64-kodiert übergeben
(keine Probleme mit Umlauten/Quotes in der Shell).

JSON-Output: `opencode run --auto --format json` liefert einen Event-Stream
(zeilenweise JSON). Wir sammeln alle `text`-Events einer Antwort und geben sie
als einen String zurück. Session wird über `--session <id>` fortgeführt, damit
Chat-Verlauf erhalten bleibt.
"""

from __future__ import annotations

import base64
import json
import logging
import subprocess
import uuid

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 120  # Sekunden pro Aufruf


class OpenCodeError(Exception):
    """Fehler beim OpenCode-Aufruf (nicht erreichbar, Timeout, kaputter Output)."""


def _encode_prompt(prompt: str) -> str:
    return base64.b64encode(prompt.encode("utf-8")).decode("ascii")


def ask(
    prompt: str, session_id: str | None = None, timeout: int = DEFAULT_TIMEOUT
) -> tuple[str, str]:
    """Sendet `prompt` an OpenCode und gibt (antwort_text, session_id) zurück.

    Bei neuem Chat (session_id=None) wird eine frische Session-ID erzeugt.
    """
    if session_id is None:
        # OpenCode erwartet Session-IDs mit Praefix "ses_"
        session_id = "ses_" + uuid.uuid4().hex[:24]

    b64 = _encode_prompt(prompt)
    ps_cmd = (
        "$p=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('"
        + b64
        + "')); "
        "opencode run --auto --format json --session " + session_id + " $p"
    )
    cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd]

    logger.debug(
        "opencode-Aufruf, Session %s, Prompt-Laenge %d", session_id, len(prompt)
    )
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as e:
        logger.error("OpenCode-Timeout nach %ds (Session %s)", timeout, session_id)
        raise OpenCodeError(
            f"OpenCode antwortet nicht innerhalb von {timeout} s."
        ) from e
    except FileNotFoundError as e:
        logger.error("opencode/powershell nicht gefunden")
        raise OpenCodeError("OpenCode ist nicht installiert oder nicht im PATH.") from e

    stdout = proc.stdout or ""
    stderr = proc.stderr or ""

    if proc.returncode != 0:
        logger.error("opencode rc=%s stderr=%s", proc.returncode, stderr[:500])
        # PowerShell schreibt Fehler oft als ErrorRecord auf stderr; komplett loggen
        err_detail = stderr.strip()[:500] or stdout.strip()[-500:]
        raise OpenCodeError(f"OpenCode-Fehler (Exit {proc.returncode}): {err_detail}")

    texts: list[str] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "text":
            part = event.get("part", {})
            t = part.get("text")
            if t:
                texts.append(t)

    answer = "\n".join(texts).strip()
    if not answer:
        logger.error("Kein Text-Event im Output. Roh-Output: %s", stdout[:500])
        raise OpenCodeError("OpenCode lieferte keine Text-Antwort (leerer Output).")
    logger.debug("OpenCode-Antwort (%d Zeichen): %s", len(answer), answer[:200])
    return answer, session_id
