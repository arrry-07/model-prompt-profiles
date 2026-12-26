# DeepSeek-V4.1-Flash Prompt Rules & Templates

> Profile ID: `deepseek-v4.1-flash` · Updated: 2026-12-26 (v3.1: replaced emotional slogans with 4 state-transition boundaries verified by long-horizon A/B runs) · Scope: `DeepSeek-V4.1-Flash` (`1214` / `1017` / `sg` iterations and thinking-mode coding / agent workflows).

## 1. Evidence (Official vs. Empirical)

**Official Sources** (`api-docs.deepseek.com` and DeepSeek-V4.1-Flash Dec 14, 2026 release notes):
1. **Architecture & Automatic Prefix Caching**: 552B MoE CED (8B input / 16B output active), 1M context window with Global KV cache compression. Keep static rules and tool declarations at the top unchanged to maximize prefix cache hits.
2. **Thinking in Tool-Use + Forced Parallel Tool Calls**: Thinking mode is enabled by default and supports native tool calling; parallel tool calling is always enabled, and multi-turn tool loops must pass back prior `reasoning_content`.
3. **Thinking Mode Ignores Sampling Penalties**: `temperature`, `presence_penalty`, and `frequency_penalty` are ignored in thinking mode. Official guidance discourages adding traditional CoT coaxing ("think step by step") while thinking mode is active.
4. **Concise System Prompts & JSON Mode**: Keep system prompts lean with explicit boundaries; include the literal word `json` plus a field schema whenever JSON output is required.

**Empirical A/B Findings (Long-Horizon Coding Agent)**:
1. **Why Emotional "Don't Overthink" Slogans Backfire**: Telling DeepSeek emotionally not to hesitate or overthink without defining concrete stop criteria triggered a massive single-step pre-edit simulation (380k+ reasoning chars before editing the first file), +35.9% wall-clock latency, and +34.8% input tokens.
2. **Four State-Transition Boundaries Fix Both Speed and Loops Without Hurting Accuracy**:
   - **Direct Execution Boundary**: When the goal is clear or the edit is small, execute or output immediately without mentally simulating the whole project.
   - **Single-Step Stop Granularity**: On multi-step work, plan only the current step's interface and test, write one module at a time, and run tests so deterministic feedback replaces mental simulation.
   - **Repetition / No-New-Evidence Exit**: Stop deliberating and switch to minimal read/test probing or implementation once weighing the same options, guessing unstated spec details, or going 2 rounds without new evidence.
   - **Tool & Retry Discipline**: Batch read-only lookups, make targeted local edits (avoid full-file rewrites), and always change hypothesis/command/path before retrying a failure (pivot or report blockers after 2 same-class failures).
   - **Verified Impact**: In paired long-horizon coding benchmarks (46 public + hidden tests), the 4-boundary guardrail preserved 100% test pass rate while cutting wall-clock time by ~39%, reasoning tokens by ~54%, peak single-block reasoning by ~73% vs. the legacy slogan, and failed shell commands by ~67%.

## 2. Core Rules

1. **D1 — Use executable state-transition boundaries** (when to act, when to stop planning, how to exit loops, how to change hypothesis on tool failure) instead of vague "think less" slogans.
2. **D2 — Strip CoT coaxing and verbose personas** that amplify internal monologue.
3. **D3 — Zero-shot goal first + module-by-module verification milestones** (plan step -> edit -> test).
4. **D4 — Explicit file boundaries + minimal local replacements** instead of open-ended "refactor everything".
5. **D5 — Explicit `json` keyword + schema** whenever JSON output is requested.

## 3. Reusable Templates

### Coding / Debugging / Multi-Step Agent (English)

```markdown
## Goal
{{GOAL}} (one sentence stating the verifiable end state)

## Scope & Entry Points
- Working directory: {{WORKDIR}}
- Target files: {{FILES}} (minimal local replacements only; no unrelated refactors)

## Milestones (Write & Verify Step-by-Step)
1. {{STEP_1}} -> verify: `{{CHECK_1}}`
2. {{STEP_2}} -> verify: `{{CHECK_2}}`
3. Final check: `{{VERIFY_CMD}}` and inspect raw output + git diff.

## Thinking & Tool Boundaries
- Plan only the current step's interface and test; write and run tests per module rather than simulating the whole project upfront.
- Stop deliberating and switch to minimal probing or implementation once repeating options, guessing unstated spec assumptions, or going 2 rounds without new evidence.
- Change hypothesis, command, or path before retrying any failed tool/test; pivot or report blockers after 2 same-class failures.
```

### 编程 / 排障 / 长任务（中文）

```markdown
## 目标
{{GOAL}}（一句话写清最终可验证结果）

## 范围与入口
- 工作目录：{{WORKDIR}}
- 目标文件：{{FILES}}（只做最小局部修改，不重写无关代码）

## 分步里程碑（逐模块落盘并验证）
1. {{STEP_1}} → 验证：`{{CHECK_1}}`
2. {{STEP_2}} → 验证：`{{CHECK_2}}`
3. 全量验收：`{{VERIFY_CMD}}`，核对真实输出与 git diff

## 思考与工具边界
- 只规划当前一步的接口与验证，写完单模块即落盘测验，不在动笔前于脑内预演全项目。
- 出现反复权衡、猜测未写规格或连续 2 轮无新证据时，立刻停想转最小取证或落地。
- 工具或测试失败须先改假设、命令或路径再试，不原样重试；同类连败 2 次立即换策或汇报阻塞。
```

### Structured JSON Extraction (English / 中文)

```markdown
Task: Extract {{FIELDS}} from the input below and return valid json matching schema {{SCHEMA}}. Use null for missing fields; never guess. Output only the json with no extra commentary.

Input:
{{INPUT}}
```

```markdown
任务：从以下材料中提取 {{FIELDS}}，输出合法 json（字段：{{SCHEMA}}），缺失值填 null，不编造。确定字段映射后直接输出，无需铺垫或反复复核。

材料：
{{INPUT}}
```
