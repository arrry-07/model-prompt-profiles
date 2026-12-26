---
name: model-prompt-profiles
license: PolyForm-Noncommercial-1.0.0
description: "Model-specific prompt rewriting, drafting, and runtime guardrail skill backed by a per-concrete-model SSOT (`profiles.json` v3). Use when drafting, optimizing, or reviewing prompts targeted at a specific LLM (e.g., DeepSeek-V4.1-Flash, GPT-6.3 Astra, GPT-6.2 Sol, Kimi-K3.2-Flash, Kimi-K3.1-Pro, MiniMax-M4, Gemini 4 Neon, Gemini Helium, Gemini 4 Carbon) or wiring per-model prompt adaptation into coding agents. If paired with a general intent-clarification skill such as `prompt-tidy`, clarify intent/self-corrections first, then apply this skill for model-specific structure and guardrails. Do not use for generic one-line factual Q&A or unrelated code edits."
---

# Model Prompt Profiles

One concrete model = one independent prompt rule set. Never reuse a single generic prompt template across different model families or generations (for example, never apply legacy GPT-5 scaffolding to GPT-6.2 Sol / GPT-6.3 Astra, never mix Kimi-K3.2-Flash with Kimi-K3.1-Pro, and never misroute DeepSeek R1/V3 into DeepSeek-V4.1-Flash).

## When to Use

- The user asks to write, rewrite, polish, or review a prompt for a specific target model.
- A prompt enhancer or agent harness needs target-model-specific style rules (`style_rules` / `style_rules_zh`), opt-in behavioral guardrails (`guardrail_rules` / `guardrail_rules_zh`), or concise runtime execution guardrails (`runtime_guardrail` / `runtime_guardrail_zh`).
- Adding or auditing prompt rules for a new concrete model (must separate official documentation from community/empirical practices).

## When NOT to Use

- Simple one-line factual questions where no prompt rewriting is requested.
- Guessing rules for an unlisted model: if the target model is not in [profiles.json](profiles.json), fall back to clean generic clarity rules (or research official docs first) instead of misrouting to another model's profile.
- Drafts that merely mention homonym tech terms (`M4 MacBook`, `Neon Postgres`, `Sol wallet`, `Carbon Design`, `Astra DB`) rather than targeting an LLM.

## Workflow

1. **Clarify intent first (if paired with `prompt-tidy`)**: Merge self-corrections and lock constraints before shaping for a specific model.
2. **Identify the concrete target model** (priority: explicit model named in the user's draft > active composer/session model > fallback to generic rewrite).
3. **Load only the matching entry** from [profiles.json](profiles.json) (use English fields for English drafts and `*_zh` fields for Chinese drafts; read the corresponding detailed reference file only when drafting complex templates or explaining rationale):
   - Gemini 4 Neon / Helium / Carbon: [references/gemini.md](references/gemini.md)
   - GPT-6.3 Astra / GPT-6.2 Sol: [references/gpt-codex.md](references/gpt-codex.md)
   - DeepSeek-V4.1-Flash (1214/1017): [references/deepseek.md](references/deepseek.md)
   - Kimi-K3.2-Flash / Kimi-K3.1-Pro: [references/kimi.md](references/kimi.md)
   - MiniMax-M4: [references/minimax-m4.md](references/minimax-m4.md)
4. **Rewrite faithfully**:
   - Preserve the user's original intent, language, file paths, identifiers, error strings, limits, and negative constraints verbatim. Never invent unmentioned technical solutions or scope.
   - Apply `style_rules` (respecting `preserveFormat` / `light` intensity if requested) and apply `guardrail_rules` only when model-specific guardrails are enabled.
   - Keep headings in the same language as the user's draft (never mix bilingual headings).
5. **Verify before adding or editing profiles**:
   - Run `python -B -X utf8 scripts/validate_profiles.py` and `python -B -X utf8 -m unittest discover -s tests -p "test_*.py"`.
   - Every new profile must cite **Official** and **Community / Empirical** sources separately in both [profiles.json](profiles.json) and its reference doc.

## Optional Runtime Hook (Codex / Claude Code)

To inject the active model's concise `runtime_guardrail` (auto-selected in English or Chinese) once per session, on model switch, and after compaction in Codex or Claude Code, wire [scripts/model_profile_hook.py](scripts/model_profile_hook.py) into `UserPromptSubmit`. See [README.md](README.md) for copy-paste hook snippets.
