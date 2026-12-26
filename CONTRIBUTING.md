# Contributing Model Profiles

Every profile in this repository follows four strict rules so the catalog stays sharp, verifiable, and free of generic filler:

1. **One concrete model = one profile**
   - Target a concrete model ID (for example `qwen-3.5-coder-32b` or `claude-4.5-sonnet`), never a broad catch-all family like `gpt` or `qwen`.
   - `match_patterns` must not accidentally match older generations or unrelated models.

2. **Separate Official Docs from Community / Empirical Evidence**
   - Cite first-party model documentation in `sources.official` and your `references/<family>.md`.
   - Put empirical agent / community observations in `sources.community`, clearly labeled as community findings rather than official specs.
   - Do not fabricate tips or copy prompt guidelines from an earlier model generation.

3. **Keep `runtime_guardrail` and `enhancer_rules` actionable**
   - `runtime_guardrail`: 1–2 concise sentences injected once per session at runtime; focus on high-leverage failure modes only.
   - `enhancer_rules`: 2–5 concrete rewrite directives telling a prompt enhancer how to structure, scope, and format drafts for that exact model (keep headings matched to the user's draft language).

4. **Verify before opening a PR**
   - Add positive and negative (anti-misrouting) test cases to `tests/test_profiles.py`.
   - Run both checks cleanly:
     ```bash
     python -B scripts/validate_profiles.py
     python -B -m unittest discover -s tests -p "test_*.py"
     ```
