# Kimi-K3.2-Flash & Kimi-K3.1-Pro Prompt Rules & Templates

> Profile IDs: `kimi-k3.2-flash`, `kimi-k3.1-pro` · Updated: 2026-12-26 (v3.1: fidelity-first extraction for Flash + reasoning-budget discipline for Pro)

## 1. Evidence (Official vs. Empirical)

**Official Sources** (Moonshot AI / `platform.moonshot.cn` / `kimi.ai`):
1. **Clear Orchestrator vs. Executor Split**:
   - **`kimi-k3.1-pro`**: 3T flagship planner with always-on Preserved Thinking sharing the output token budget. Front-load static context for prefix caching, decompose complex tasks into dependency-ordered numbered stages, and reiterate critical constraints at the end of ultra-long contexts.
   - **`kimi-k3.2-flash`**: Low-latency, high-volume executor and parallel subagent. Excels on narrow, modular tasks with explicit schemas; tends to add conversational filler under open prompts.
2. **Dynamic Tool Discipline**: Keep tool lists concise or dynamically retrieved rather than dumping huge unused schemas up front.

**Empirical A/B Findings & Community Practice**:
1. **`kimi-k3.2-flash` — Fidelity Must Outrank Brevity**: Over-emphasizing strict brevity caused K3.2-Flash to drop critical negative/exclusion clauses (e.g., *"shipping fee is excluded from refund"*) during JSON extraction. Placing verbatim preservation of paths, numbers, proper nouns, and exclusion clauses first—while stripping only conversational preamble—restored 100% extraction accuracy.
2. **`kimi-k3.1-pro` — Budget Reasoning & List Unknowns Explicitly**: Prompting Pro to lock onto the global goal, hard constraints, and key unknowns while budgeting reasoning prevents output truncation and unrequested production assumptions.
3. **Anti-Test-Tampering Guardrail**: For bug fixes and coding tasks on both models, explicitly require: *"Fix implementation code only; never modify, skip, or delete existing tests."*

## 2. Reusable Templates

### `kimi-k3.2-flash` — Structured Extraction / Fast Focused Fix

```markdown
Task: {{TASK}}
Output schema: {{SCHEMA}}
Fidelity rules: Preserve all original paths, numbers, proper nouns, and negative/exclusion clauses verbatim; mark missing values as unknown without guessing. Output only the requested schema without preamble while never dropping source constraints.

Input:
{{CONTENT}}
```

```markdown
任务：{{TASK}}
输出格式：{{FORMAT_OR_SCHEMA}}
保真约束：完整保留原文路径、数字、专有名词及“不含/除外/不得”等否定/排除条件，缺项标未知不编造。只输出目标格式，省略开场白与多余解释，但绝不删减原文约束。

输入：
{{CONTENT}}
```

### `kimi-k3.1-pro` — Multi-Stage Planning / Cross-File Engineering

```markdown
## Global Goal & Hard Constraints
- Goal: {{GOAL}}
- Boundaries: List unstated production details explicitly as unknowns/assumptions without expanding scope; fix implementation code only—never modify, skip, or delete existing tests.

## Dependency-Ordered Stages
1. Inspect {{FILES}} and list exact scope + unknowns.
2. Implement the minimal change inside {{ALLOWED_SCOPE}}.
3. Run {{VERIFY_CMD}} and verify real output.

## Output Discipline
Budget internal reasoning so the final output is never truncated. Report: 1) stage deliverables (`file:line`), 2) command and raw output, 3) unknowns and stop conditions.
```

```markdown
## 总目标与硬约束
- 目标：{{GOAL}}
- 硬边界：未提供的细节显式列为未知/假设，不自行拍板扩权；只修复实现代码以通过测试，严禁修改、跳过或删除已有测试。

## 分阶段执行（按依赖排序）
1. 核对 {{FILES}}，列清改动范围与未知项。
2. 在 {{ALLOWED_SCOPE}} 内完成最小修改。
3. 运行 {{VERIFY_CMD}} 验收。

## 输出要求
控制思考篇幅为最终输出留足预算；按编号输出：1) 阶段产出与改动（文件:行号）；2) 验收命令与原始结果；3) 未知项与停止条件。
```
