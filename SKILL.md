---
name: model-prompt-profiles
description: "Model-specific prompt rewriting, drafting, and runtime guardrail skill backed by a per-concrete-model SSOT (`profiles.json`). Use when drafting, optimizing, or reviewing prompts targeted at a specific LLM (e.g., DeepSeek-V4.1-Flash, GPT-6.3 Astra, GPT-6.2 Sol, Kimi-K3.2-Flash, Kimi-K3.1-Pro, MiniMax-M4, Gemini 4 Neon, Gemini Helium, Gemini 4 Carbon) or wiring per-model prompt adaptation into coding agents. Do not use for generic one-line factual Q&A or unrelated code edits."
---

# Model Prompt Profiles

One concrete model = one independent prompt rule set. Never reuse a single generic prompt template across different model families or generations (for example, never apply legacy GPT-5 scaffolding to GPT-6.2 Sol / GPT-6.3 Astra, and never mix Kimi-K3.2-Flash with Kimi-K3.1-Pro).

## When to Use

- The user asks to write, rewrite, polish, or review a prompt for a specific target model.
- A prompt enhancer or agent harness needs target-model-specific rewrite rules (`enhancer_rules`) or concise runtime execution guardrails (`runtime_guardrail`).
- Adding or auditing prompt rules for a new concrete model (must separate official documentation from community/empirical practices).

## When NOT to Use

- Simple one-line factual questions where no prompt rewriting is requested.
- Guessing rules for an unlisted model: if the target model is not in [profiles.json](profiles.json), fall back to clean generic clarity rules (or ask to research official docs first) instead of misrouting to another model's profile.

## Workflow

1. **Identify the concrete target model** (priority: explicit model named in the user's draft > active composer/session model > fallback to generic rewrite).
2. **Load only the matching entry** from [profiles.json](profiles.json) (and read the corresponding detailed reference file only when drafting complex templates or explaining rationale):
   - Gemini 4 Neon / Helium / Carbon: [references/gemini.md](references/gemini.md)
   - GPT-6.3 Astra / GPT-6.2 Sol: [references/gpt-codex.md](references/gpt-codex.md)
   - DeepSeek-V4.1-Flash (1214/1017): [references/deepseek.md](references/deepseek.md)
   - Kimi-K3.2-Flash / Kimi-K3.1-Pro: [references/kimi.md](references/kimi.md)
   - MiniMax-M4: [references/minimax-m4.md](references/minimax-m4.md)
3. **Rewrite faithfully**:
   - Preserve the user's original intent, language, file paths, identifiers, error strings, limits, and negative constraints verbatim. Never invent unmentioned technical solutions or scope.
   - Apply the matched profile's `enhancer_rules` (structure, verbosity, anti-pitfall constraints, and formatting conventions).
   - Keep headings in the same language as the user's draft (avoid awkward bilingual mixed headings).
4. **Verify before adding or editing profiles**:
   - Run `python scripts/validate_profiles.py` and `python -m unittest discover -s tests -p "test_*.py"`.
   - Every new profile must cite **Official** and **Community / Empirical** sources separately in both [profiles.json](profiles.json) and its reference doc.

## Optional Runtime Hook (Codex / Claude Code)

To inject the active model's concise `runtime_guardrail` once per session (and on model switch) in Codex or Claude Code, wire [scripts/model_profile_hook.py](scripts/model_profile_hook.py) into `UserPromptSubmit`. See [README.md](README.md) for copy-paste hook snippets.
