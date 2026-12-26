# GPT-6.3 Astra & GPT-6.2 Sol Prompt Rules & Templates

> Profile IDs: `gpt-6.3-astra` and `gpt-6.2-sol` · Updated: 2026-12-26 · Strictly scoped to OpenAI GPT-6 / Codex agent models (do **not** apply legacy GPT-5 boilerplate).

## 1. Evidence (Official vs. Community)

**Official Sources** (`learn.chatgpt.com/guides/best-practices`, OpenAI Prompt Engineering & GPT-6 / Codex Prompting Guide):
1. **Four-Part Codex Structure**: Organize coding prompts into **Goal**, **Context** (exact file/log/test pointers), **Constraints**, and **Done When** (verifiable checks). Match heading language to the user's draft (never mix bilingual headings).
2. **Streamline Legacy Prompts for GPT-6.3 Astra**: Remove bloated GPT-5 style lectures and conflicting `MUST / NEVER` rules; Astra already follows repository conventions well and degrades when micromanaged.
3. **Model Split (`gpt-6.3-astra` vs. `gpt-6.2-sol`)**: Use `gpt-6.2-sol` for focused daily edits and single-module tasks; use `gpt-6.3-astra` for cross-module debugging, concurrency/state-machine bugs, hard refactors, and deep reviews.
4. **Decouple Reasoning Effort**: Control reasoning depth via `reasoning_effort` rather than prose CoT prompts.
5. **Explicit Done When**: Concrete completion criteria prevent premature stop before tests and diff review finish.

**Community & Empirical Findings**:
- **Anti-Over-Defensive Coding**: Explicitly forbid speculative `try/catch` blocks, silent fallbacks, dead compatibility layers, and impossible-state branches; require **fail-loudly errors with context** and minimal, direct fixes.
- **Counterexample-Driven Reviews**: When reviewing diffs with Astra, ask for concrete failure/edge-case counterexamples backed by `file:line` evidence rather than stylistic nitpicks.

## 2. Astra vs. Sol Quick Comparison

| Dimension | `gpt-6.3-astra` | `gpt-6.2-sol` |
| --- | --- | --- |
| Best for | Hard concurrency/state bugs, cross-module refactors, deep code audits | Focused daily backend edits, clean single-module features & unit tests |
| Prompt shape | 4-part skeleton + invariants + anti-over-defensive guardrail + diff/test persistence | Compact 4-point checklist with exact entry file & minimal verify command |
| Common pitfall | Speculative fallbacks / dead shims / stopping before full diff check | Mixing wide multi-service exploration into a single quick edit |

## 3. Reusable Templates

### `gpt-6.3-astra` — Hard Debugging / Cross-Module Engineering (English / 中文)

```markdown
## Goal
{{GOAL}} (state the invariant and pass criteria clearly)

## Context
- Working directory: {{WORKDIR}}
- Key files & nearby tests: {{FILES}}
- Editable scope: {{ALLOWED_SCOPE}} (preserve unrelated workspace edits)

## Constraints
- Read relevant source and nearby tests first; make the minimal complete fix.
- No speculative try/catch, silent fallbacks, dead compatibility shims, or defensive branches for impossible internal states; errors must fail loudly with context.
- Confirm any unresolved choice that changes externally visible behavior before editing; decide internal implementation details autonomously.

## Done When
- `{{VERIFY_CMD}}` passes cleanly and final `git diff` is verified.
- Report: summary of changes (`file:line`), key trade-offs, raw verification tail output, and untested scope.
```

```markdown
## 目标
{{GOAL}}（写清业务不变式与通过标准）

## 入口与上下文
- 工作目录：{{WORKDIR}}
- 核心文件与近邻测试：{{FILES}}
- 可改范围：{{ALLOWED_SCOPE}}；保留工作区无关改动

## 约束
- 先读相关源码与近邻测试，再做最小完整改动。
- 禁止猜测性 try/catch、静默兜底、无用兼容层及针对不可能内部状态的多余防御；错误必须带上下文显式失败。
- 遇影响外部可见行为的未决点先确认再改；其余内部细节自行决定并一次做到验收。

## 完成标准
- 运行 `{{VERIFY_CMD}}` 确认全部通过，并核对最终 `git diff`。
- 回报：改动摘要（`文件:行号`）、关键取舍、真实命令输出与未测项。
```

### `gpt-6.2-sol` — Focused Daily Edit (English / 中文)

```markdown
Goal: {{GOAL}}
Context: {{FILES}} (edit only {{ALLOWED_SCOPE}})
Constraints: Read the real code first and make the minimal complete edit; no speculative try/catch, silent swallowing, or dead compatibility shims—errors must fail loudly with context.
Done When: `{{VERIFY_CMD}}` passes; report changed locations and any untested scope.
```

```markdown
目标：{{GOAL}}
入口：{{FILES}}（只改 {{ALLOWED_SCOPE}}）
约束：先读真实代码再做最小完整改动；禁止猜测性 try/catch、静默吞错与多余兼容层，错误带上下文显式失败。
验收：运行 `{{VERIFY_CMD}}` 确认通过，完成后回报改动位置与未测项。
```
