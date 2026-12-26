# GPT-6.3 Astra & GPT-6.2 Sol Prompt Rules & Templates

> Profile IDs: `gpt-6.3-astra`, `gpt-6.2-sol` · Updated: 2026-12-26 (v3.1: OpenAI Outcome-First streamlining + ultra-compact Sol guardrail to eliminate latency friction)

## 1. Evidence (Official vs. Empirical)

**Official Sources** (`learn.chatgpt.com/guides/best-practices`, `developers.openai.com/api/docs/guides/prompt-engineering`):
1. **Outcome-First 4-Part Codex Structure**: Specify **Goal**, **Context** (exact entry files/tests), **Constraints**, and **Done When**—avoid legacy GPT-5 step-by-step micromanagement.
2. **Streamline Defensive Bloat**: Stacking conflicting `MUST/NEVER` rules and procedural hand-holding introduces reasoning friction and triggers unnecessary approval-pause loops.
3. **Bias Toward Action**: Grant autonomy for routine reversible edits; pause only when missing information materially changes externally visible contracts or irreversible behavior.
4. **Decouple Reasoning Depth**: Control depth via `reasoning_effort` / persistence settings rather than CoT coaxing in prose.

**Empirical A/B Findings & Community Practice**:
1. **Anti-Over-Defensive Code**: Explicitly require errors to fail loudly with context—forbidding speculative `try/catch`, silent fallbacks, and dead compatibility shims.
2. **Keep `gpt-6.2-sol` Ultra-Compact**: In paired A/B tests, verbose workflow guardrails inflated Sol latency by +71% and output tokens by +55% with zero accuracy benefit; keep Sol guardrails short and target-focused.

## 2. Astra vs. Sol Quick Comparison

| Dimension | `gpt-6.3-astra` | `gpt-6.2-sol` |
| --- | --- | --- |
| Best fit | Complex multi-file engineering, deep debugging, persistent closure | Fast single-module edits, structured fixes, low-latency tasks |
| Guardrail focus | Outcome-first autonomous closure + fail-loudly + pause only on external contract/irreversible ambiguities | Minimal complete edit + fail-loudly + direct execution without procedural bloat |

## 3. Reusable Templates

### `gpt-6.3-astra` — Complex Engineering / Deep Debugging

```markdown
## Goal
{{GOAL}} (state invariants and pass criteria)

## Context & Scope
- Working directory: {{WORKDIR}}
- Entry files & nearby tests: {{FILES}}
- Editable scope: {{ALLOWED_SCOPE}} (preserve unrelated changes)

## Constraints
- Outcome-first autonomous closure: decide routine reversible details directly; pause only for externally visible contract or irreversible ambiguities.
- Errors must fail loudly with context; no speculative try/catch, silent fallbacks, or dead compatibility shims.

## Done When
- {{VERIFY_CMD}} passes and final git diff is inspected; report changes (`file:line`), raw output tail, and untested scope.
```

```markdown
## 目标
{{GOAL}}（写清业务不变式与通过标准）

## 入口与范围
- 工作目录：{{WORKDIR}}
- 核心文件与近邻测试：{{FILES}}
- 可改范围：{{ALLOWED_SCOPE}}（保留工作区无关改动）

## 约束
- 结果导向自主闭环：常规可逆细节自行决断，仅影响对外可见契约或不可逆变更时先确认。
- 错误带上下文显式失败，禁猜测性 try/catch、静默兜底与无用兼容层。

## 完成标准
- 跑通 {{VERIFY_CMD}} 并核对最终 git diff，附改动摘要（文件:行号）、原始末尾输出与未测项。
```

### `gpt-6.2-sol` — Fast Focused Edit

```markdown
Goal: {{GOAL}}
Entry: {{FILES}} (edit only {{ALLOWED_SCOPE}})
Constraint: minimal complete edit; errors fail loudly with context (no speculative try/catch or silent fallback).
Done when: {{VERIFY_CMD}} passes; briefly report changes and untested scope.
```

```markdown
目标：{{GOAL}}
入口：{{FILES}}（只改 {{ALLOWED_SCOPE}}）
约束：单一目标最小改动；错误带上下文显式失败，禁猜测性 try/catch 或静默兜底。
验收：跑 {{VERIFY_CMD}} 并直报结果与未测项。
```
