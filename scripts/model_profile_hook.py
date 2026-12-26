#!/usr/bin/env python3
"""Portable UserPromptSubmit hook for Codex and Claude Code.

Injects the active concrete model's concise runtime_guardrail once per session
(and re-injects automatically if the model changes mid-session).

Zero third-party dependencies (Python 3.9+ stdlib only).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

DEFAULT_PROFILES_PATH = Path(__file__).resolve().parent.parent / "profiles.json"
STATE_DIR = Path(tempfile.gettempdir()) / "model-prompt-profiles-hook-state"
TAIL_READ_BYTES = 131072


def resolve_profiles_path() -> Path:
    custom = os.environ.get("MODEL_PROMPT_PROFILES") or os.environ.get("MAGPIE_MODEL_PROFILES")
    return Path(custom).expanduser() if custom else DEFAULT_PROFILES_PATH


def load_profiles(path: Path | None = None) -> list[dict]:
    target = path or resolve_profiles_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        rows = data.get("profiles", [])
        return [row for row in rows if isinstance(row, dict) and row.get("id")]
    except Exception:
        return []


def match_model(model_name: str, profiles: list[dict]) -> dict | None:
    text = (model_name or "").strip()
    if not text:
        return None
    for profile in profiles:
        for pat in profile.get("match_patterns", []):
            try:
                if re.search(pat, text, re.IGNORECASE):
                    return profile
            except re.error:
                continue
    return None


def _extract_model_from_transcript(transcript_path: str) -> str:
    if not transcript_path:
        return ""
    p = Path(transcript_path)
    if not p.is_file():
        return ""
    try:
        size = p.stat().st_size
        with p.open("rb") as fh:
            if size > TAIL_READ_BYTES:
                fh.seek(size - TAIL_READ_BYTES)
            raw = fh.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

    for line in reversed(raw.splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        for candidate in (
            obj.get("model"),
            (obj.get("payload") or {}).get("model") if isinstance(obj.get("payload"), dict) else None,
            (obj.get("message") or {}).get("model") if isinstance(obj.get("message"), dict) else None,
        ):
            if isinstance(candidate, str) and candidate.strip():
                return candidate.strip()
    return ""


def _read_default_model_from_host(host: str) -> str:
    home = Path.home()
    if host == "codex":
        cfg = home / ".codex" / "config.toml"
        if cfg.is_file():
            text = cfg.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r'(?m)^\s*model\s*=\s*"([^"]+)"', text)
            if m:
                return m.group(1).strip()
    elif host == "claude":
        cfg = home / ".claude" / "settings.json"
        if cfg.is_file():
            try:
                obj = json.loads(cfg.read_text(encoding="utf-8", errors="ignore"))
                val = obj.get("model") or (obj.get("env") or {}).get("ANTHROPIC_MODEL")
                if isinstance(val, str) and val.strip():
                    return val.strip()
            except Exception:
                pass
    return ""


def resolve_active_model(payload: dict, host: str) -> str:
    for key in ("model", "active_model", "target_model"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    from_transcript = _extract_model_from_transcript(str(payload.get("transcript_path") or ""))
    if from_transcript:
        return from_transcript
    return _read_default_model_from_host(host)


def _state_file(host: str, session_id: str, state_dir: Path = STATE_DIR) -> Path:
    digest = hashlib.sha256(f"{host}:{session_id}".encode("utf-8")).hexdigest()[:24]
    return state_dir / f"{digest}.json"


def build_hook_output(
    payload: dict,
    host: str,
    *,
    profiles: list[dict] | None = None,
    state_dir: Path = STATE_DIR,
) -> dict | None:
    catalog = profiles if profiles is not None else load_profiles()
    if not catalog:
        return None
    model_name = resolve_active_model(payload, host)
    profile = match_model(model_name, catalog)
    if not profile:
        return None
    guardrail = str(profile.get("runtime_guardrail") or "").strip()
    if not guardrail:
        return None

    session_id = str(payload.get("session_id") or payload.get("conversation_id") or "").strip()
    profile_id = str(profile["id"])
    if session_id:
        state_path = _state_file(host, session_id, state_dir)
        try:
            if state_path.is_file():
                prev = json.loads(state_path.read_text(encoding="utf-8"))
                if prev.get("profile_id") == profile_id:
                    return None
        except Exception:
            pass
        try:
            state_dir.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps({"profile_id": profile_id, "model": model_name}, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception:
            pass

    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": guardrail,
        }
    }


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    host = args[0].strip().lower() if args else "codex"
    raw = sys.stdin.read().strip()
    try:
        payload = json.loads(raw) if raw else {}
        if not isinstance(payload, dict):
            payload = {}
    except Exception:
        payload = {}

    out = build_hook_output(payload, host)
    if out:
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
