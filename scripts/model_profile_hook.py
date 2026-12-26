#!/usr/bin/env python3
"""Portable UserPromptSubmit hook for Codex and Claude Code.

Detects the active concrete model of the current session, looks up its concise
runtime guardrail from `profiles.json` (auto-selecting English or Chinese), and
injects it once per session—plus automatically on mid-session model switches or
after context compaction—to preserve prompt prefix caching.

Zero third-party dependencies (Python 3.9+ stdlib only).
Read-only on config/transcripts; never echoes or logs user input.
Fail-open: any error exits 0 with `{}`.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import stat as stat_mod
import sys
from pathlib import Path

LIMIT = 4 * 1024 * 1024
TAIL_BYTES = 512 * 1024
MAX_PROFILES_BYTES = 256 * 1024
DEFAULT_PROFILES_PATH = Path(__file__).resolve().parent.parent / "profiles.json"
SLASH_CMD = re.compile(r"^/[-\w:]+(?:\s|$)")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")


def default_state_dir() -> Path:
    """Return a private user-owned state directory (avoiding shared /tmp)."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA")
        root = Path(base) if base else (Path.home() / "AppData" / "Local")
        return root / "model-prompt-profiles" / "hook-state"
    xdg = os.environ.get("XDG_STATE_HOME") or os.environ.get("XDG_CACHE_HOME")
    root = Path(xdg).expanduser() if xdg else (Path.home() / ".cache")
    return root / "model-prompt-profiles" / "hook-state"


def resolve_profiles_path() -> Path:
    custom = os.environ.get("MODEL_PROMPT_PROFILES") or os.environ.get("MAGPIE_MODEL_PROFILES")
    return Path(custom).expanduser() if custom else DEFAULT_PROFILES_PATH


def load_profiles(path: Path | None = None) -> list[dict]:
    target = path or resolve_profiles_path()
    try:
        st = target.stat()
        if not stat_mod.S_ISREG(st.st_mode) or st.st_size > MAX_PROFILES_BYTES:
            return []
        data = json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []
    rows = data.get("profiles") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return []
    return [row for row in rows if isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"].strip()]


def match_model(model_name: str, profiles: list[dict]) -> dict | None:
    text = (model_name or "").strip()
    if not text:
        return None
    for profile in profiles:
        for pat in profile.get("match_patterns") or ():
            if not isinstance(pat, str) or not pat or len(pat) > 300:
                continue
            try:
                if re.search(pat, text, re.IGNORECASE):
                    return profile
            except re.error:
                continue
    return None


def _tail_lines(path: Path) -> list[bytes]:
    try:
        with path.open("rb") as fh:
            size = fh.seek(0, os.SEEK_END)
            offset = max(0, size - TAIL_BYTES)
            fh.seek(offset)
            raw = fh.read(TAIL_BYTES)
    except OSError:
        return []
    lines = raw.splitlines()
    return lines[1:] if offset and lines else lines


def _codex_model_from_transcript(path: Path) -> tuple[str, str]:
    model = ""
    boundary = ""
    for raw in reversed(_tail_lines(path)):
        if b'"turn_context"' not in raw and b'"compacted"' not in raw and b'"context_compacted"' not in raw:
            continue
        try:
            rec = json.loads(raw)
        except (ValueError, RecursionError):
            continue
        if not isinstance(rec, dict):
            continue
        kind = rec.get("type")
        payload = rec.get("payload") if isinstance(rec.get("payload"), dict) else {}
        if not model and kind == "turn_context" and isinstance(payload.get("model"), str):
            model = payload["model"].strip()
        if not boundary and (
            kind == "compacted"
            or (kind == "event_msg" and payload.get("type") == "context_compacted")
        ):
            boundary = str(rec.get("timestamp") or "compacted")
        if model and boundary:
            break
    return model, boundary


def _codex_model_from_sqlite(codex_home: Path, thread_id: str) -> str:
    if not thread_id:
        return ""
    try:
        databases = sorted(
            codex_home.glob("state_*.sqlite"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
    except OSError:
        return ""
    for database in databases[:3]:
        conn = None
        try:
            conn = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.2)
            cols = {row[1] for row in conn.execute("PRAGMA table_info(threads)")}
            if "id" not in cols or "model" not in cols:
                continue
            row = conn.execute("SELECT model FROM threads WHERE id=?", (thread_id,)).fetchone()
            if row and isinstance(row[0], str) and row[0].strip():
                return row[0].strip()
        except (OSError, sqlite3.Error):
            continue
        finally:
            if conn is not None:
                try:
                    conn.close()
                except sqlite3.Error:
                    pass
    return ""


def _parse_top_level_toml_model(text: str) -> str:
    """Parse top-level `model = "..."` before the first `[section]` header (Python 3.9+ stdlib)."""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            break
        m = re.match(r'^model\s*=\s*(?:"([^"]+)"|\'([^\']+)\')', line)
        if m:
            return (m.group(1) or m.group(2) or "").strip()
    return ""


def _codex_default_model(codex_home: Path) -> str:
    cfg = codex_home / "config.toml"
    if not cfg.is_file():
        return ""
    try:
        return _parse_top_level_toml_model(cfg.read_text(encoding="utf-8-sig"))
    except OSError:
        return ""


def _claude_state_from_transcript(path: Path) -> tuple[str, str, set[str]]:
    """Return (latest_model, latest_compact_boundary, guardrails_injected_since_compact)."""
    model = ""
    boundary = ""
    injected: set[str] = set()
    after_compact = True
    for raw in reversed(_tail_lines(path)):
        try:
            rec = json.loads(raw)
        except (ValueError, RecursionError):
            continue
        if not isinstance(rec, dict):
            continue
        rec_type = rec.get("type")
        if rec_type == "system" and rec.get("subtype") == "compact_boundary":
            if not boundary:
                boundary = str(rec.get("uuid") or rec.get("timestamp") or "compact")
            after_compact = False
            continue
        if after_compact and rec_type == "attachment":
            att = rec.get("attachment")
            if isinstance(att, dict) and att.get("type") == "hook_additional_context":
                for ctx in att.get("content") or ():
                    if isinstance(ctx, str) and ctx.strip():
                        injected.add(ctx.strip())
            continue
        if not model and rec_type == "assistant" and not rec.get("isSidechain"):
            msg = rec.get("message")
            if isinstance(msg, dict):
                cand = msg.get("model")
                if isinstance(cand, str) and cand.strip() and cand != "<synthetic>":
                    model = cand.strip()
    return model, boundary, injected


def _claude_default_model(home: Path | None = None) -> str:
    env_model = (os.environ.get("ANTHROPIC_MODEL") or "").strip()
    if env_model:
        return env_model
    cfg = (home or Path.home()) / ".claude" / "settings.json"
    if not cfg.is_file():
        return ""
    try:
        obj = json.loads(cfg.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return ""
    if not isinstance(obj, dict):
        return ""
    val = obj.get("model") or (obj.get("env") or {}).get("ANTHROPIC_MODEL")
    return val.strip() if isinstance(val, str) else ""


def _read_default_model_from_host(host: str, home: Path | None = None) -> str:
    if host == "codex":
        codex_home = Path(os.environ.get("CODEX_HOME") or ((home or Path.home()) / ".codex")).expanduser()
        return _codex_default_model(codex_home)
    if host == "claude":
        return _claude_default_model(home)
    return ""


def _resolve_codex_state(payload: dict, home: Path | None = None) -> tuple[str, str]:
    for key in ("model", "active_model", "target_model"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            model = val.strip()
            tpath = str(payload.get("transcript_path") or "").strip()
            boundary = _codex_model_from_transcript(Path(tpath))[1] if tpath and Path(tpath).is_file() else ""
            return model, boundary

    tpath = str(payload.get("transcript_path") or "").strip()
    t_model, boundary = _codex_model_from_transcript(Path(tpath)) if tpath and Path(tpath).is_file() else ("", "")
    if t_model:
        return t_model, boundary

    codex_home = Path(os.environ.get("CODEX_HOME") or ((home or Path.home()) / ".codex")).expanduser()
    thread_id = str(
        payload.get("session_id")
        or payload.get("thread_id")
        or os.environ.get("CODEX_THREAD_ID")
        or os.environ.get("CODEX_SESSION_ID")
        or ""
    ).strip()
    sql_model = _codex_model_from_sqlite(codex_home, thread_id)
    if sql_model:
        return sql_model, boundary
    return _codex_default_model(codex_home), boundary


def _resolve_claude_state(payload: dict, home: Path | None = None) -> tuple[str, str, set[str]]:
    tpath = str(payload.get("transcript_path") or "").strip()
    t_model, boundary, injected = (
        _claude_state_from_transcript(Path(tpath)) if tpath and Path(tpath).is_file() else ("", "", set())
    )
    for key in ("model", "active_model", "target_model"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip(), boundary, injected
    if t_model:
        return t_model, boundary, injected
    return _claude_default_model(home), boundary, injected


def select_guardrail(profile: dict, prompt_text: str) -> str:
    lang_override = (os.environ.get("MODEL_PROMPT_PROFILES_LANG") or "").strip().lower()
    use_zh = lang_override.startswith("zh") or (not lang_override.startswith("en") and bool(CJK_RE.search(prompt_text)))
    if use_zh:
        return str(profile.get("runtime_guardrail_zh") or profile.get("runtime_guardrail") or "").strip()
    return str(profile.get("runtime_guardrail") or profile.get("runtime_guardrail_zh") or "").strip()


def _ensure_private_dir(state_dir: Path) -> bool:
    try:
        if state_dir.exists():
            if state_dir.is_symlink() or not state_dir.is_dir():
                return False
            if os.name != "nt" and state_dir.stat().st_uid != os.getuid():
                return False
            return True
        state_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
        if os.name != "nt":
            os.chmod(state_dir, 0o700)
        return True
    except OSError:
        return False


def _state_file(host: str, session_id: str, state_dir: Path) -> Path:
    digest = hashlib.sha256(f"{host}:{session_id}".encode("utf-8")).hexdigest()[:24]
    return state_dir / f"{digest}.json"


def _read_state(path: Path) -> dict | None:
    try:
        if path.is_symlink() or not path.is_file():
            return None
        if os.name != "nt" and path.stat().st_uid != os.getuid():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _write_state(path: Path, data: dict) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(str(path), flags, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False)
    except OSError:
        pass


def build_hook_output(
    payload: dict,
    host: str,
    *,
    profiles: list[dict] | None = None,
    state_dir: Path | None = None,
    home: Path | None = None,
) -> dict | None:
    event = payload.get("hook_event_name")
    if event and event != "UserPromptSubmit":
        return None
    if payload.get("agent_id"):
        return None

    prompt_text = str(payload.get("prompt") or "")
    if prompt_text and SLASH_CMD.match(prompt_text.lstrip()):
        return None

    catalog = profiles if profiles is not None else load_profiles()
    if not catalog:
        return None

    injected_in_transcript: set[str] = set()
    if host == "claude":
        model_name, boundary, injected_in_transcript = _resolve_claude_state(payload, home)
    else:
        model_name, boundary = _resolve_codex_state(payload, home)

    profile = match_model(model_name, catalog)
    if not profile:
        return None

    guardrail = select_guardrail(profile, prompt_text)
    if not guardrail:
        return None

    if guardrail in injected_in_transcript:
        return None

    session_id = str(
        payload.get("session_id")
        or payload.get("conversation_id")
        or payload.get("thread_id")
        or (os.environ.get("CODEX_THREAD_ID") if host == "codex" else "")
        or ""
    ).strip()
    profile_id = str(profile["id"])

    if session_id:
        resolved_dir = state_dir or default_state_dir()
        if _ensure_private_dir(resolved_dir):
            sp = _state_file(host, session_id, resolved_dir)
            prev = _read_state(sp)
            if prev and prev.get("profile_id") == profile_id:
                prev_boundary = str(prev.get("boundary") or "")
                # Same profile & no NEW compaction boundary (ignore empty boundary when old compaction aged past tail window).
                if boundary == prev_boundary or (not boundary and prev_boundary):
                    return None
            _write_state(
                sp,
                {
                    "profile_id": profile_id,
                    "model": model_name,
                    "boundary": boundary or (str(prev.get("boundary") or "") if prev else ""),
                },
            )

    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": guardrail,
        }
    }


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    host = args[0].strip().lower() if args else "codex"
    try:
        raw_bytes = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw_bytes) > LIMIT:
            sys.stdout.buffer.write(b"{}\n")
            return 0
        raw_text = raw_bytes.decode("utf-8-sig", errors="replace").strip()
        payload = json.loads(raw_text) if raw_text else {}
        if not isinstance(payload, dict):
            payload = {}
    except Exception:
        sys.stdout.buffer.write(b"{}\n")
        return 0

    try:
        out = build_hook_output(payload, host)
    except Exception:
        out = None

    encoded = (json.dumps(out if out is not None else {}, ensure_ascii=False) + "\n").encode("utf-8")
    sys.stdout.buffer.write(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
