# Changelog

## 3.0.0 — 2026-12-26

- **Schema v3 (`style_rules` / `guardrail_rules` + Bilingual Support)**: Split `enhancer_rules` into `style_rules` and `guardrail_rules` so prompt enhancers can physically suppress model guardrails when disabled, and added English canonical fields alongside `*_zh` Chinese equivalents for all 9 concrete profiles (`runtime_guardrail`, `style_rules`, `guardrail_rules`).
- **Strict Anti-False-Positive Regexes**: Removed bare `\bm4\b`, tightened `neon`/`sol`/`carbon`/`astra`/`helium` patterns against non-model tech nouns (e.g., `M4 MacBook`, `Neon Postgres`, `Sol wallet`, `Carbon Design`, `Astra DB`), added left-boundary checks before Chinese verbs, and added negative lookaheads on bare `deepseek` so `DeepSeek R1` / `DeepSeek-V3` never misroute to `deepseek-v4.1-flash`.
- **Hardened Portable Runtime Hook (`scripts/model_profile_hook.py`)**: Added binary UTF-8 I/O, UTF-8 BOM handling, bounded 4 MiB stdin reads, `{}` JSON output on skip, `hook_event_name` / subagent `agent_id` / slash-command guards, Codex & Claude compaction boundary re-injection (with >512 KiB tail-aging guard), Claude `isSidechain`/`<synthetic>` filtering, safe top-level TOML parsing (Python 3.9+ stdlib only), private user-owned `0o700` state dir (`O_NOFOLLOW`), and locale-aware guardrail selection.
- **Stronger Validation & Parity**: `scripts/validate_profiles.py` now enforces `profiles.schema.json` `additionalProperties: false` invariants and probes both `match_patterns` and `explicit_draft_patterns` against false-positive test suites; added `scripts/sync_check.py` for downstream plugin parity checks; pinned GitHub Actions to commit SHAs.
- **Bilingual Docs & Templates**: Added English templates alongside Chinese equivalents across all 5 `references/*.md`, aligned `README.md` and `README.zh-CN.md`, and documented `npx skills add` and Windows/macOS/Linux hook paths.

## 2.0.0 — 2026-12-26

- Initial public release with 9 concrete model profiles (`deepseek-v4.1-flash`, `gpt-6.3-astra`, `gpt-6.2-sol`, `kimi-k3.2-flash`, `kimi-k3.1-pro`, `minimax-m4`, `gemini-4-neon`, `gemini-helium`, `gemini-4-carbon`), `SKILL.md`, `profiles.schema.json`, `validate_profiles.py`, portable `model_profile_hook.py`, and GitHub Actions CI.
