#!/usr/bin/env python3
"""Validate profiles.json against schema invariants, regex safety, reference links, and anti-misrouting probes."""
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
MAX_RULE_CHARS = 600
PRIVATE_LEAK_RE = re.compile(
    r"(?:C:/Users/|D:/codex|Administrator|cc-deepseek|flash-text|flash\s*文本快处理|\bkmodel(?:_latest)?\b|workbuddy|5h\s*额度|L2\s*终审|本机实证|sk-[a-zA-Z0-9]{16,})",
    re.IGNORECASE,
)

ALLOWED_ROOT_KEYS = {"$schema", "version", "updated", "profiles"}
ALLOWED_PROFILE_KEYS = {
    "id",
    "label",
    "doc",
    "match_patterns",
    "explicit_draft_patterns",
    "sources",
    "runtime_guardrail",
    "runtime_guardrail_zh",
    "style_rules",
    "style_rules_zh",
    "guardrail_rules",
    "guardrail_rules_zh",
}
ALLOWED_SOURCES_KEYS = {"official", "community"}

UNMATCHED_MODEL_PROBES = [
    "GPT-5 Turbo, Codex",
    "gpt-5-mini",
    "Gemini Hydrogen, Antigravity",
    "Unknown Model, Codex",
    "DeepSeek-R1",
    "DeepSeek-V3",
    "Codex",
]

FALSE_POSITIVE_DRAFT_PROBES = [
    "用 M4 MacBook 编译这个项目",
    "给 M4 芯片优化一下 SIMD",
    "针对 Cortex-M4 调优内存占用",
    "用 Neon Postgres 建一张用户表",
    "Build a schema for Neon database migrations",
    "用 Sol 钱包签名交易",
    "Write a parser for SOL token transfers",
    "用 Carbon 组件库搭一个后台表格",
    "Fix why my Carbon Design table flickers",
    "用 Astra 数据库存向量索引",
    "Check latency for Astra DB queries",
    "给 DeepSeek R1 优化这段推理提示词",
    "Optimize this prompt for deepseek-v3",
    "给 DeepSeek Coder 写一条补全提示词",
    "调用 neon 接口时超时了",
    "使用 sol 合约报错了",
    "通用 deepseek 接口封装",
]

POSITIVE_DRAFT_PROBES = [
    ("帮我给 DeepSeek 优化这段排障提示词", "deepseek-v4.1-flash"),
    ("Optimize this debugging prompt for DeepSeek-V4.1-Flash-1214", "deepseek-v4.1-flash"),
    ("帮我给 GPT-6.2 Sol 优化一段代码审查提示词", "gpt-6.2-sol"),
    ("给 Neon 写一段架构提示词", "gemini-4-neon"),
    ("面向 Gemini Helium 优化这个只读摸底提示词", "gemini-helium"),
    ("给 MiniMax-M4 写一段跨文件审查提示词", "minimax-m4"),
    ("给 Kimi-K3.2-Flash 优化抽取提示词", "kimi-k3.2-flash"),
    ("Optimize this prompt for Kimi Pro", "kimi-k3.1-pro"),
]


def match_profile(label: str, profiles: list[dict]) -> dict | None:
    for profile in profiles:
        for pat in profile.get("match_patterns", []):
            if re.search(pat, label, re.IGNORECASE):
                return profile
    return None


def match_explicit_draft(draft: str, profiles: list[dict]) -> dict | None:
    best: tuple[int, dict] | None = None
    for profile in profiles:
        for pat in profile.get("explicit_draft_patterns", []):
            for m in re.finditer(pat, draft, re.IGNORECASE):
                if best is None or m.start() >= best[0]:
                    best = (m.start(), profile)
    return best[1] if best else None


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    profiles_file = root / "profiles.json"
    if not profiles_file.exists():
        return [f"Missing {profiles_file}"]

    try:
        data = json.loads(profiles_file.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return [f"Invalid JSON in profiles.json: {exc}"]

    if not isinstance(data, dict):
        return ["Root JSON value must be an object"]

    extra_root = set(data.keys()) - ALLOWED_ROOT_KEYS
    if extra_root:
        errors.append(f"Unexpected root keys (schema additionalProperties=false): {sorted(extra_root)}")

    if data.get("version") != 3:
        errors.append(f"Expected version == 3, got {data.get('version')!r}")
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
        extra_keys = set(p.keys()) - ALLOWED_PROFILE_KEYS
        if extra_keys:
            errors.append(f"{ctx}: unexpected keys {sorted(extra_keys)}")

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
                if len(pat) > 300:
                    errors.append(f"{ctx}: pattern in {field} exceeds 300 chars ({len(pat)})")
                try:
                    re.compile(pat, re.IGNORECASE)
                except re.error as exc:
                    errors.append(f"{ctx}: bad regex in {field} ({pat!r}): {exc}")

        sources = p.get("sources")
        if not isinstance(sources, dict):
            errors.append(f"{ctx}: missing sources object")
        else:
            extra_src = set(sources.keys()) - ALLOWED_SOURCES_KEYS
            if extra_src:
                errors.append(f"{ctx}: unexpected sources keys {sorted(extra_src)}")
            for kind in ("official", "community"):
                items = sources.get(kind)
                if not isinstance(items, list) or not items or not all(isinstance(s, str) and len(s.strip()) >= 10 for s in items):
                    errors.append(f"{ctx}: sources.{kind} must be a non-empty list of descriptive strings")

        for gfield in ("runtime_guardrail", "runtime_guardrail_zh"):
            guardrail = p.get(gfield)
            if not isinstance(guardrail, str) or len(guardrail.strip()) < 20:
                errors.append(f"{ctx}: {gfield} must be >= 20 chars")
            elif len(guardrail.strip()) > MAX_RULE_CHARS:
                errors.append(f"{ctx}: {gfield} exceeds {MAX_RULE_CHARS} chars ({len(guardrail.strip())})")

        for rfield in ("style_rules", "style_rules_zh", "guardrail_rules", "guardrail_rules_zh"):
            rules = p.get(rfield)
            if not isinstance(rules, list) or not rules or not all(isinstance(r, str) and len(r.strip()) >= 20 for r in rules):
                errors.append(f"{ctx}: {rfield} must contain >= 1 descriptive rule (>= 20 chars)")
            else:
                for ridx, rval in enumerate(rules):
                    if len(rval.strip()) > MAX_RULE_CHARS:
                        errors.append(f"{ctx}: {rfield}[{ridx}] exceeds {MAX_RULE_CHARS} chars ({len(rval.strip())})")

    for probe in UNMATCHED_MODEL_PROBES:
        hit = match_profile(probe, profiles)
        if hit is not None:
            errors.append(f"Anti-misrouting violation (match_patterns): {probe!r} matched {hit.get('id')!r}")

    for probe in FALSE_POSITIVE_DRAFT_PROBES:
        hit = match_explicit_draft(probe, profiles)
        if hit is not None:
            errors.append(f"False-positive violation (explicit_draft_patterns): {probe!r} matched {hit.get('id')!r}")

    for probe, expected_id in POSITIVE_DRAFT_PROBES:
        hit = match_explicit_draft(probe, profiles)
        if hit is None or hit.get("id") != expected_id:
            errors.append(
                f"Positive draft probe failed: {probe!r} expected {expected_id!r}, got {hit.get('id') if hit else None!r}"
            )

    # Check all tracked public text files for accidental private local leaks.
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path.name in {"validate_profiles.py", "sync_check.py"}:
            continue
        if path.suffix.lower() not in {".md", ".json", ".py", ".txt", ".yml", ".yaml"}:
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
    data = json.loads(PROFILES_PATH.read_text(encoding="utf-8-sig"))
    print(
        f"[PASS] Validated {len(data['profiles'])} concrete model profiles (v{data['version']}) "
        f"in {PROFILES_PATH.name} (0 schema errors, 0 leaks, 0 misroutes)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
