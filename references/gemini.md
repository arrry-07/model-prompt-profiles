# Gemini 4 Neon / Helium / Carbon Prompt Rules & Templates

> Profile IDs: `gemini-4-neon`, `gemini-helium`, `gemini-4-carbon` · Updated: 2026-12-26 (v3.1: sharper three-way specialization across Neon, Helium, and Carbon)

## 1. Model Matrix & Official Hard Specs

**Official Sources** (`ai.google.dev/gemini-api/docs/prompting-strategies`, `thinking`, `aistudio.google.com/docs/whats-new-gemini-4-neon.md`, `whats-new-gemini-helium.md`, `choosing-a-model.md`):
- **Deprecated Sampling Params**: Gemini 3.5+ Flash and all Gemini 4 models deprecate `temperature`, `top_p`, and `top_k`. Control determinism with `thinking_level` and explicit schemas.
- **95% Implicit Prefix Cache**: Automatic at >=4,096 tokens (no explicit `cachedContents`). Place static rules and large context first, concrete task last with a bridging anchor (`"Based on the materials above..."`).
- **Default Concise Output**: Gemini 3/4 models default to terse responses; explicitly request full detail at the end when complete specs or code are needed.
- **Native Tools Only**: Never ask for hand-written pseudo-JSON tool calls when native tools are undeclared.

| Profile ID | Thinking Levels (Default Bold) | Distinct Specialization |
| --- | --- | --- |
| `gemini-4-neon` | `low`, `medium`, **`high`**, `xhigh` | Anti-glazing evidence priority + positive minimal path within allowlist + explicit verbosity override |
| `gemini-helium` | `minimal`, `low`, `medium`, **`high`**, `xhigh` | Fast bounded execution + verbatim tool-backed `file:line` (zero estimation) + UI/screenshot/PDF-to-source mapping + compact reports |
| `gemini-4-carbon` | `low`, **`medium`**, `high` (no `xhigh`) | Independent premise/invariant verification + edge counterexample/repro falsification + deterministic test & full evidence closure |

## 2. Community & Empirical Findings

- **Positive Directives Over Stacked Prohibitions**: Replace long lists of `"do not"` clauses with clear positive instructions (keep prohibitions only for hard red lines).
- **Flat 1-Level Structure**: Use either clean Markdown OR 1-level flat XML—never nested XML or mixed formats.
- **2-Strike Pivot**: Pivot hypothesis or report blockers after 2 consecutive identical failures to avoid spinning under high confidence.

## 3. Reusable Templates

### `gemini-4-neon` — Multi-File Engineering / Review

```xml
<prompt>
<context>
Working directory: {{WORKDIR}}
Entry files: {{FILES}}
Background: {{CONTEXT}}
</context>
<scope>
- Editable: {{ALLOWED_SCOPE}}
- Read-only: {{FORBIDDEN_SCOPE}}
</scope>
<rules>
- Prioritize facts and source evidence over agreement; challenge flawed premises with evidence before proposing edits.
- Take the clean minimal positive path within the editable allowlist.
- Pivot hypothesis or report blockers after 2 consecutive identical failures.
</rules>
<task>
Based on the materials above, complete: {{GOAL}}.
Verbosity: {{Concise direct conclusions / Expand completely with zero omission}}.
Verification: include exact commands, raw tail output, and untested scope.
</task>
</prompt>
```

### `gemini-helium` — Fast Targeted Task / Read-Only Exploration / Multimodal UI

```markdown
Goal: {{GOAL}}
Scope: inspect/edit only {{SCOPE}}
Rules:
- Every `file:line` citation and symbol must come verbatim from real tool outputs—never estimate.
- When reviewing screenshots, UI, or PDFs, map each visual region directly to the corresponding source component.
- Keep output within {{LIMIT}}; pivot or report blockers after 2 consecutive identical failures.
```

### `gemini-4-carbon` — Deep Verification / Hard Concurrency or Security Root Cause

```markdown
# Symptoms & Hard Invariants
- Symptoms: {{SYMPTOMS}}
- Eliminated hypotheses: {{ELIMINATED}}
- Hard invariants: {{INVARIANTS}}

# Reference Materials
{{DOCS_OR_CODE}}

# Task
Based on the materials above:
1. Independently verify premises and invariants, then falsify candidate root causes with edge counterexamples or minimal repros.
2. Apply the minimal safe fix and verify with deterministic tests (`{{VERIFY_CMD}}`).
3. Provide the complete `file:line` evidence chain, test outputs, and residual risks without omitting key steps.
```
