# Model Prompt Profiles

**English** | [简体中文](README.zh-CN.md)

A cross-host **Agent Skill** and **machine-readable Single Source of Truth (`profiles.json`)** for **per-concrete-model prompt optimization and runtime guardrails**.

Different models fail in very different ways: DeepSeek-V4.1-Flash can spin in hesitation loops if coaxed with CoT phrases; Kimi-K3.2-Flash tends to over-explain unless output schema and length are locked; Gemini 4 models deprecated sampling parameters and default to overly terse output on long specs; GPT-6.3 Astra degrades when fed bloated legacy GPT-5 scaffolding.

This project enforces one rule: **one concrete model = one independent rule set**, grounded strictly in separated **Official Documentation** and **Community / Empirical Evidence**—never generic one-size-fits-all boilerplate and never cross-generation misrouting.

## Covered Concrete Models (v2 · 9 Profiles)

| Profile ID | Concrete Model | Core Strength | Primary Pitfall Addressed | Reference |
| --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash` | DeepSeek-V4.1-Flash (1214/1017) | 552B MoE CED, 1M Global KV cache, self-feedback RL coding | Overthinking & hesitation loops; CoT coaxing degrades quality | [deepseek.md](references/deepseek.md) |
| `gpt-6.3-astra` | GPT-6.3 Astra | Hard backend engineering, deep audits, persistent execution | Legacy GPT-5 bloat & over-defensive try/catch shims | [gpt-codex.md](references/gpt-codex.md) |
| `gpt-6.2-sol` | GPT-6.2 Sol | Fast, focused single-module backend edits | Over-defensive fallbacks & bloated multi-service scope | [gpt-codex.md](references/gpt-codex.md) |
| `kimi-k3.2-flash` | Kimi-K3.2-Flash | High-frequency low-latency extraction & execution | Official over-explaining tendency; test tampering shortcuts | [kimi.md](references/kimi.md) |
| `kimi-k3.1-pro` | Kimi-K3.1-Pro | 3T flagship planner with always-on Preserved Thinking | Unrequested assumptions on long horizons; test tampering | [kimi.md](references/kimi.md) |
| `minimax-m4` | MiniMax-M4 | 2.74T/66B MoE, Always-On Interleaved Thinking, architecture review | Skipping secondary questions in dense paragraphs; cross-file blind spots; 429 burn | [minimax-m4.md](references/minimax-m4.md) |
| `gemini-4-neon` | Gemini 4 Neon | Planning, complex refactors, 1M + 95% implicit prefix cache | Sycophancy, terse-by-default omission, deprecated sampling params | [gemini.md](references/gemini.md) |
| `gemini-helium` | Gemini Helium | Fast coding, UI, parallel subagents, 288 DPI PDF & auto video | Estimated line numbers, verbose context overhead | [gemini.md](references/gemini.md) |
| `gemini-4-carbon` | Gemini 4 Carbon | Hard verification & deep debugging (max `high`, no `xhigh`) | Missing eliminated hypotheses / invariants slows convergence | [gemini.md](references/gemini.md) |

> Unrecognized or legacy models (such as `GPT-5 Turbo` or `Gemini Hydrogen`) **never** misroute to an unrelated profile—they cleanly return unmatched so callers fall back to generic rewriting.

## Ecosystem & Integrations

- **Agent Skill (this repo)**: Works directly with Claude Code, Codex, Antigravity, Cursor, and any `SKILL.md`-compatible agent.
- **Orca Desktop GUI Plugin**: [orca-prompt-booster](https://github.com/arrry-07/orca-prompt-booster) — one-click in-place prompt enhancement beside Send with a dedicated **Profiles** settings tab and 7 tuning controls (ships built-in defaults synced from this repo and hot-reloads any custom `profiles.json`).
- **Antigravity Powertools**: [agy-powertools PR #881](https://github.com/WhiteBr1ck/agy-powertools/pull/881) — native per-model prompt adaptation and tuning settings consuming the exact same `profiles.json` schema.

## Install

### 1. As a Cross-Host Agent Skill

Clone into your agent's skills directory:

```bash
# Claude Code
git clone https://github.com/arrry-07/model-prompt-profiles ~/.claude/skills/model-prompt-profiles

# Codex
git clone https://github.com/arrry-07/model-prompt-profiles ~/.codex/skills/model-prompt-profiles

# Antigravity
git clone https://github.com/arrry-07/model-prompt-profiles ~/.gemini/config/skills/model-prompt-profiles

# Project-local (Cursor / universal)
git clone https://github.com/arrry-07/model-prompt-profiles .agents/skills/model-prompt-profiles
```

### 2. Optional Runtime Guardrail Hook (Codex / Claude Code)

`scripts/model_profile_hook.py` (Python 3.9+ stdlib only, zero external dependencies) injects the active concrete model's concise `runtime_guardrail` **once per session** (and automatically re-injects if you switch models mid-session).

Example `~/.codex/hooks.json` or `~/.claude/settings.json` entry under `UserPromptSubmit`:

```json
{
  "type": "command",
  "command": "python -B /path/to/model-prompt-profiles/scripts/model_profile_hook.py codex",
  "timeout": 5
}
```

Pass `claude` instead of `codex` for Claude Code. Optionally set `MODEL_PROMPT_PROFILES=/custom/path/to/profiles.json` to override the catalog location.

### 3. Point Plugins to Your Local Checkout (Optional)

In **Prompt Booster for Orca** (Settings → Profiles) or **agy-powertools**, set the custom `profiles.json` path—or export `MAGPIE_MODEL_PROFILES` / `MODEL_PROMPT_PROFILES`—to hot-reload local edits with zero restart.

## Validation & Tests

Zero third-party dependencies required (Python 3.9+):

```bash
python -B scripts/validate_profiles.py
python -B -m unittest discover -s tests -p "test_*.py"
```

## Contributing New Models

Community PRs for additional concrete models (e.g., Claude 4.x, Qwen 3.x, GLM, Llama) are very welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first: every new profile must target a **concrete model**, separate **Official** vs **Community** sources, include non-misrouting regex tests, and pass `validate_profiles.py` + `unittest`.

## License

[MIT](LICENSE).
