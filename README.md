# Model Prompt Profiles

[![Validate Profiles](https://github.com/arrry-07/model-prompt-profiles/actions/workflows/validate.yml/badge.svg)](https://github.com/arrry-07/model-prompt-profiles/actions/workflows/validate.yml)
[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-orange.svg)](LICENSE)

**English** | [简体中文](README.zh-CN.md)

A cross-host **Agent Skill** and **machine-readable Single Source of Truth (`profiles.json` v3)** for **per-concrete-model prompt optimization and runtime guardrails**, with first-class **English + Chinese** support.

Different models fail in very different ways: DeepSeek-V4.1-Flash can spin in hesitation loops if coaxed with CoT phrases; Kimi-K3.2-Flash tends to over-explain unless output schema and length are locked; Gemini 4 models deprecated sampling parameters and default to overly terse output on long specs; GPT-6.3 Astra degrades when fed bloated legacy GPT-5 scaffolding.

This project enforces three strict invariants:
1. **One concrete model = one independent rule set** (never misrouting legacy or homonym terms like `GPT-5`, `DeepSeek-R1`, `Gemini Hydrogen`, `M4 MacBook`, `Neon Postgres`, or `Sol wallet`).
2. **Separated `style_rules` and `guardrail_rules`** so disabling behavioral guardrails in downstream enhancers works cleanly without contradicting embedded instructions.
3. **Separated Official vs. Community Evidence** with bilingual templates and zero third-party runtime dependencies.

## Covered Concrete Models (v3 · 9 Profiles)

| Profile ID | Concrete Model | Core Strength | Primary Pitfall Addressed | Reference |
| --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash` | DeepSeek-V4.1-Flash (1214/1017) | 552B MoE CED, 1M Global KV cache, self-feedback RL coding | Overthinking & hesitation loops; CoT coaxing degrades quality | [deepseek.md](references/deepseek.md) |
| `gpt-6.3-astra` | GPT-6.3 Astra | Hard backend engineering, deep audits, persistent execution | Legacy GPT-5 bloat & over-defensive try/catch shims | [gpt-codex.md](references/gpt-codex.md) |
| `gpt-6.2-sol` | GPT-6.2 Sol | Fast, focused single-module backend edits | Over-defensive fallbacks & bloated multi-service scope | [gpt-codex.md](references/gpt-codex.md) |
| `kimi-k3.2-flash` | Kimi-K3.2-Flash | High-frequency low-latency extraction & execution | Official over-explaining tendency; test tampering shortcuts | [kimi.md](references/kimi.md) |
| `kimi-k3.1-pro` | Kimi-K3.1-Pro | 3T flagship planner with always-on Preserved Thinking | Unrequested assumptions on long horizons; test tampering | [kimi.md](references/kimi.md) |
| `minimax-m4` | MiniMax-M4 | 2.74T/66B MoE, Always-On Interleaved Thinking, architecture review | Skipping secondary questions in dense paragraphs; cross-file blind spots | [minimax-m4.md](references/minimax-m4.md) |
| `gemini-4-neon` | Gemini 4 Neon | Planning, complex refactors, 1M + 95% implicit prefix cache | Sycophancy, terse-by-default omission, deprecated sampling params | [gemini.md](references/gemini.md) |
| `gemini-helium` | Gemini Helium | Fast coding, UI, parallel subagents, 288 DPI PDF & auto video | Estimated line numbers, verbose context overhead | [gemini.md](references/gemini.md) |
| `gemini-4-carbon` | Gemini 4 Carbon | Hard verification & deep debugging (max `high`, no `xhigh`) | Missing eliminated hypotheses / invariants slows convergence | [gemini.md](references/gemini.md) |

## Ecosystem & Integrations

- **Agent Skill (this repo)**: Works directly with Claude Code, Codex, Antigravity, Cursor, and any `SKILL.md`-compatible agent.
- **Orca Desktop GUI Plugin**: [orca-prompt-booster](https://github.com/arrry-07/orca-prompt-booster) — one-click in-place prompt enhancement beside Send with a dedicated **Profiles** settings tab and 7 tuning controls (ships built-in defaults synced from this repo and hot-reloads any custom `profiles.json`).
- **Antigravity Powertools**: [agy-powertools PR #881](https://github.com/WhiteBr1ck/agy-powertools/pull/881) — native per-model prompt adaptation and tuning settings consuming the exact same profile schema.

## Install

### 1. As a Cross-Host Agent Skill

Option A — via the universal `skills` CLI:

```bash
npx skills add arrry-07/model-prompt-profiles
```

Option B — clone directly into your agent's skills folder:

```bash
# Claude Code (macOS / Linux)
git clone https://github.com/arrry-07/model-prompt-profiles ~/.claude/skills/model-prompt-profiles

# Codex (macOS / Linux)
git clone https://github.com/arrry-07/model-prompt-profiles ~/.codex/skills/model-prompt-profiles

# Antigravity (macOS / Linux)
git clone https://github.com/arrry-07/model-prompt-profiles ~/.gemini/config/skills/model-prompt-profiles

# Project-local (Cursor / universal)
git clone https://github.com/arrry-07/model-prompt-profiles .agents/skills/model-prompt-profiles
```

On Windows PowerShell, replace `~` with `$HOME` (for example `git clone https://github.com/arrry-07/model-prompt-profiles "$HOME/.codex/skills/model-prompt-profiles"`).

### 2. Optional Runtime Guardrail Hook (Codex / Claude Code)

`scripts/model_profile_hook.py` (Python 3.9+ stdlib only, zero external dependencies) injects the active concrete model's concise `runtime_guardrail` (auto-choosing English or Chinese based on prompt language, overridable via `MODEL_PROMPT_PROFILES_LANG=en|zh`) **once per session**, automatically re-injecting on mid-session model switches or after context compaction while storing dedup state in a private user-owned directory.

Example `~/.codex/hooks.json` or `~/.claude/settings.json` entry under `UserPromptSubmit`:

```json
{
  "type": "command",
  "command": "python3 -B /absolute/path/to/model-prompt-profiles/scripts/model_profile_hook.py codex",
  "timeout": 5
}
```

- Pass `claude` instead of `codex` for Claude Code.
- On Windows, use `python -B <YOUR_HOME>/.codex/skills/model-prompt-profiles/scripts/model_profile_hook.py codex` (replace `<YOUR_HOME>` with your expanded user profile path rather than `~`).
- Optionally set `MODEL_PROMPT_PROFILES=/custom/path/to/profiles.json` to override the catalog location.

### 3. Point Plugins to Your Local Checkout (Optional)

In **Prompt Booster for Orca** (Settings → Profiles) or **agy-powertools**, set the custom `profiles.json` path—or export `MODEL_PROMPT_PROFILES`—to hot-reload local edits with zero restart.

## Validation, Parity & Tests

Zero third-party dependencies required (Python 3.9+):

```bash
python -B -X utf8 scripts/validate_profiles.py
python -B -X utf8 -m unittest discover -s tests -p "test_*.py" -v
python -B -X utf8 scripts/sync_check.py   # optional: verify sibling plugin checkouts stay in sync
```

## Contributing New Models

Community PRs for additional concrete models (e.g., Claude 4.x, Qwen 3.x, GLM, Llama) are very welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## License

Current versions are licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE) (see [NOTICE](NOTICE) for required attribution).

- **Permitted (free)**: Personal study, research, experimentation, hobby projects, and other noncommercial purposes.
- **Commercial use / resale**: Commercial use, paid redistribution, or closed-source commercial bundling requires a separate commercial license from the copyright holder (`arrry-07`). Please reach out via a GitHub issue to inquire.
- **Historical commits**: Commits published prior to the license change were distributed under MIT; copies already obtained from those earlier commits remain governed by MIT for that snapshot.
