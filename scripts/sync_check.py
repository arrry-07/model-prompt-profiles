#!/usr/bin/env python3
"""Check built-in profile parity between model-prompt-profiles/profiles.json and downstream plugin checkouts.

Usage:
    python -B -X utf8 scripts/sync_check.py [path/to/orca-prompt-booster] [path/to/agy-powertools]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILES_PATH = ROOT / "profiles.json"


PRIVATE_ALIAS_RE = re.compile(
    r"cc-deepseek|flash-text|flash\s*文本快处理|\bkmodel(?:_latest)?\b",
    re.IGNORECASE,
)
SCAN_SUFFIXES = {".ts", ".tsx", ".js", ".mjs", ".cjs", ".json", ".md"}


def scan_private_leaks(label: str, repo_dir: Path) -> list[str]:
    errors: list[str] = []
    for sub in ("page", "tests"):
        sub_dir = repo_dir / sub
        if not sub_dir.is_dir():
            continue
        for file_path in sorted(sub_dir.rglob("*")):
            if not file_path.is_file() or file_path.suffix.lower() not in SCAN_SUFFIXES:
                continue
            text = file_path.read_text(encoding="utf-8-sig", errors="replace")
            m = PRIVATE_ALIAS_RE.search(text)
            if m:
                rel = file_path.relative_to(repo_dir).as_posix()
                errors.append(f"[{label}] Private routing alias {m.group(0)!r} leaked into {rel}")
    return errors


def check_target(label: str, target_file: Path, expected_ids: list[str], expected_updated: str, repo_dir: Path | None = None) -> list[str]:
    if not target_file.is_file():
        return [f"[{label}] File not found: {target_file}"]
    text = target_file.read_text(encoding="utf-8-sig")
    errors: list[str] = []
    for pid in expected_ids:
        if f"'{pid}'" not in text and f'"{pid}"' not in text:
            errors.append(f"[{label}] Missing concrete profile ID {pid!r} in {target_file}")
    if expected_updated not in text:
        errors.append(f"[{label}] Synced date marker {expected_updated!r} not found in {target_file}")
    m = PRIVATE_ALIAS_RE.search(text)
    if m:
        errors.append(f"[{label}] Private routing alias {m.group(0)!r} leaked into {target_file}")
    if repo_dir is not None:
        errors.extend(scan_private_leaks(label, repo_dir))
    return errors


def main(argv: list[str] | None = None) -> int:
    data = json.loads(PROFILES_PATH.read_text(encoding="utf-8-sig"))
    expected_ids = [row["id"] for row in data["profiles"]]
    expected_updated = data["updated"]

    args = argv if argv is not None else sys.argv[1:]
    sibling = ROOT.parent
    targets: list[tuple[str, Path, Path | None]] = []
    if args:
        for raw in args:
            p = Path(raw)
            if p.is_dir():
                for rel in ("src/model-profiles.ts", "lib/model-prompt-profiles.mjs"):
                    if (p / rel).is_file():
                        targets.append((p.name, p / rel, p))
            else:
                targets.append((p.name, p, None))
    else:
        for name, rel in (
            ("orca-prompt-booster", "src/model-profiles.ts"),
            ("agy-powertools", "lib/model-prompt-profiles.mjs"),
        ):
            cand = sibling / name / rel
            if cand.is_file():
                targets.append((name, cand, sibling / name))

    if not targets:
        print("[SKIP] No sibling downstream plugin files found.")
        return 0

    all_errors: list[str] = []
    for label, path, repo_dir in targets:
        all_errors.extend(check_target(label, path, expected_ids, expected_updated, repo_dir))

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    print(f"[PASS] Verified {len(expected_ids)} profile IDs ({expected_updated}) + page/tests leak scan across {len(targets)} downstream target(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
