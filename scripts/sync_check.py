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


def check_target(label: str, target_file: Path, expected_ids: list[str], expected_updated: str) -> list[str]:
    if not target_file.is_file():
        return [f"[{label}] File not found: {target_file}"]
    text = target_file.read_text(encoding="utf-8-sig")
    errors: list[str] = []
    for pid in expected_ids:
        if f"'{pid}'" not in text and f'"{pid}"' not in text:
            errors.append(f"[{label}] Missing concrete profile ID {pid!r} in {target_file}")
    if expected_updated not in text:
        errors.append(f"[{label}] Synced date marker {expected_updated!r} not found in {target_file}")
    if re.search(r"cc-deepseek|flash-text|kmodel_latest", text, re.IGNORECASE):
        errors.append(f"[{label}] Private routing alias leaked into {target_file}")
    return errors


def main(argv: list[str] | None = None) -> int:
    data = json.loads(PROFILES_PATH.read_text(encoding="utf-8-sig"))
    expected_ids = [row["id"] for row in data["profiles"]]
    expected_updated = data["updated"]

    args = argv if argv is not None else sys.argv[1:]
    sibling = ROOT.parent
    targets: list[tuple[str, Path]] = []
    if args:
        for raw in args:
            p = Path(raw)
            if p.is_dir():
                for rel in ("src/model-profiles.ts", "lib/model-prompt-profiles.mjs"):
                    if (p / rel).is_file():
                        targets.append((p.name, p / rel))
            else:
                targets.append((p.name, p))
    else:
        for name, rel in (
            ("orca-prompt-booster", "src/model-profiles.ts"),
            ("agy-powertools", "lib/model-prompt-profiles.mjs"),
        ):
            cand = sibling / name / rel
            if cand.is_file():
                targets.append((name, cand))

    if not targets:
        print("[SKIP] No sibling downstream plugin files found.")
        return 0

    all_errors: list[str] = []
    for label, path in targets:
        all_errors.extend(check_target(label, path, expected_ids, expected_updated))

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    print(f"[PASS] Verified {len(expected_ids)} profile IDs ({expected_updated}) across {len(targets)} downstream target(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
