# Contributing Model Profiles

Every profile in this repository follows four strict rules so the catalog stays sharp, verifiable, and free of generic filler:

1. **One concrete model = one profile**
   - Target a concrete model ID (for example `qwen-3.5-coder-32b` or `claude-4.5-sonnet`), never a broad catch-all family like `gpt` or `qwen`.
   - `match_patterns` must not accidentally match older generations or unrelated models.
   - `explicit_draft_patterns` must not false-trigger on homonym tech nouns (e.g., `M4 MacBook`, `Neon Postgres`, `Sol wallet`, `Carbon Design`, `Astra DB`) or older generations (`DeepSeek R1`, `DeepSeek-V3`).

2. **Separate Official Docs from Community / Empirical Evidence**
   - Cite first-party model documentation in `sources.official` and your `references/<family>.md`.
   - Put empirical agent / community observations in `sources.community`, clearly labeled as community findings rather than official specs.
   - Do not fabricate tips or copy prompt guidelines from an earlier model generation.

3. **Keep `style_rules`, `guardrail_rules`, and `runtime_guardrail` separated and bilingual**
   - `runtime_guardrail` / `runtime_guardrail_zh`: 1–2 concise sentences injected once per session at runtime; focus on high-leverage failure modes only.
   - `style_rules` / `style_rules_zh`: structure, verbosity, and phrasing guidance (qualified so `preserveFormat: true` and `light` intensity are respected).
   - `guardrail_rules` / `guardrail_rules_zh`: opt-in execution guardrails that downstream enhancers only inject when model guardrails are enabled.

4. **Verify before opening a PR**
   - Add positive and negative (anti-misrouting & false-positive) test cases to `scripts/validate_profiles.py` and `tests/test_profiles.py`.
   - Run both checks cleanly:
     ```bash
     python -B -X utf8 scripts/validate_profiles.py
     python -B -X utf8 -m unittest discover -s tests -p "test_*.py" -v
     ```
