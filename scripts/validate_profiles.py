#!/usr/bin/env python3
"""Validate profiles.json structure, regexes, reference links, and anti-misrouting invariants."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILES_PATH = ROOT / "profiles.json"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DOC_RE = re.compile(r"^references/[a-z0-9._-]+\.md$")
PRIVATE_LEAK_RE = re.compile(
    r"(?:C:/Users/|D:/codex|Administrator|cc-deepseek|flash-text|kmodel_latest|workbuddy|sk-[a-zA-Z0-9]{16,})",
    re.IGNORECASE,
)

UNMATCHED_PROBES = [
    "GPT-5 Turbo, Codex",
    "gpt-5-mini",
    "Gemini Hydrogen, Antigravity",
    "Unknown Model, Codex",
]


def match_profile(label: str, profiles: list[dict]) -> dict | None:
    for profile in profiles:
        for pat in profile.get("match_patterns", []):
            if re.search(pat, label, re.IGNORECASE):
                return profile
    return None


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    profiles_file = root / "profiles.json"
    if not profiles_file.exists():
        return [f"Missing {profiles_file}"]

    try:
        data = json.loads(profiles_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"Invalid JSON in profiles.json: {exc}"]

    if data.get("version") != 2:
        errors.append(f"Expected version == 2, got {data.get('version')!r}")
    if not isinstance(data.get("updated"), str) or not DATE_RE.match(data["updated"]):
        errors.append(f"Invalid updated date: {data.get('updated')!r}")

    profiles = data.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        errors.append("profiles must be a non-empty list")
        return errors

    seen_ids: set[str] = set()
    for idx, p in enumerate(profiles):
        ctx = f"profiles[{idx}]"
        if not isinstance(p, dict):
            errors.append(f"{ctx}: must be an object")
            continue
        pid = p.get("id")
        if not isinstance(pid, str) or not ID_RE.match(pid):
            errors.append(f"{ctx}: invalid id {pid!r}")
        elif pid in seen_ids:
            errors.append(f"{ctx}: duplicate id {pid!r}")
        else:
            seen_ids.add(pid)
            ctx = f"profile({pid})"

        if not isinstance(p.get("label"), str) or len(p["label"].strip()) < 2:
            errors.append(f"{ctx}: missing label")

        doc = p.get("doc")
        if not isinstance(doc, str) or not DOC_RE.match(doc):
            errors.append(f"{ctx}: doc must match references/<name>.md, got {doc!r}")
        elif not (root / doc).exists():
            errors.append(f"{ctx}: referenced doc does not exist: {doc}")

        for field in ("match_patterns", "explicit_draft_patterns"):
            pats = p.get(field)
            if not isinstance(pats, list) or (field == "match_patterns" and not pats):
                errors.append(f"{ctx}: {field} must be a list" + (" (non-empty)" if field == "match_patterns" else ""))
                continue
            for pat in pats:
                if not isinstance(pat, str) or len(pat) < 2:
                    errors.append(f"{ctx}: invalid pattern in {field}: {pat!r}")
                    continue
                try:
                    re.compile(pat, re.IGNORECASE)
                except re.error as exc:
                    errors.append(f"{ctx}: bad regex in {field} ({pat!r}): {exc}")

        sources = p.get("sources")
        if not isinstance(sources, dict):
            errors.append(f"{ctx}: missing sources object")
        else:
            for kind in ("official", "community"):
                items = sources.get(kind)
                if not isinstance(items, list) or not items or not all(isinstance(s, str) and len(s.strip()) >= 10 for s in items):
                    errors.append(f"{ctx}: sources.{kind} must be a non-empty list of descriptive strings")

        guardrail = p.get("runtime_guardrail")
        if not isinstance(guardrail, str) or len(guardrail.strip()) < 20:
            errors.append(f"{ctx}: runtime_guardrail must be >= 20 chars")

        rules = p.get("enhancer_rules")
        if not isinstance(rules, list) or len(rules) < 2 or not all(isinstance(r, str) and len(r.strip()) >= 20 for r in rules):
            errors.append(f"{ctx}: enhancer_rules must contain >= 2 descriptive rules")

    for probe in UNMATCHED_PROBES:
        hit = match_profile(probe, profiles)
        if hit is not None:
            errors.append(f"Anti-misrouting violation: {probe!r} matched {hit.get('id')!r}")

    # Check all tracked public text files for accidental private local leaks.
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path.name == "validate_profiles.py":
            continue
        if path.suffix.lower() not in {".md", ".json", ".py", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        m = PRIVATE_LEAK_RE.search(text)
        if m:
            errors.append(f"Private/local token leak in {path.relative_to(root)}: {m.group(0)!r}")

    return errors


def main() -> int:
    errors = validate(ROOT)
    if errors:
        print(f"[FAIL] {len(errors)} validation error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    data = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    print(f"[PASS] Validated {len(data['profiles'])} concrete model profiles in {PROFILES_PATH.name} (0 leaks, 0 misroutes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
