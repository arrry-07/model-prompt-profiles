# MiniMax-M4 Prompt Rules & Templates

> Profile ID: `minimax-m4` · Updated: 2026-12-26 (v3.1: keep planning inside interleaved thinking, emit numbered findings directly, and guard cross-file ripples)

## 1. Evidence (Official vs. Empirical)

**Official Sources** (MiniMax-M4 Technical Documentation):
1. **Always-On Interleaved Thinking**: 2.74T total / 66B active MoE with 1M context and permanently enabled adaptive interleaved thinking (`Plan -> Act -> Reflect`). Never strip thinking history between multi-turn tool calls, and use `effort` (`low`–`max`) to scale depth.
2. **Prompt Structure**: Place static background above `---` and actionable instructions below to maximize prefix caching; replace vague verbs ("take a look") with concrete verifiable actions and declare the exact output format.

**Empirical A/B Findings & Community Practice**:
1. **Do Not Force a Long Visible Plan Preamble**: Because Always-On Interleaved Thinking already consumes part of the output budget, instructing MiniMax-M4 to print a multi-point "review plan" before findings starves the actual answer under tight output budgets. Keep planning inside internal thinking and output numbered findings/edits directly.
2. **Separate Multiple Questions onto Numbered Lines**: Packing multiple questions into a single paragraph causes secondary questions to be skipped.
3. **Guard Cross-File Ripple Blindness**: Explicitly list direct upstream/downstream callers and ask to verify state/transaction/idempotency consistency.
4. **Targeted Slice Reads**: Read only relevant files/slices instead of unbounded full-repository scans to control rate-limit and quota consumption.

## 2. Reusable Templates — Architecture / Risk Audit

```markdown
## Context & Scope
- Entry files: {{ENTRY_FILES}}
- Direct upstream/downstream callers (verify contracts & state consistency): {{RELATED_FILES}}
- Read boundary: read targeted slices only; no unbounded full-repo scans.

---

## Numbered Audit Items (Keep Planning in Internal Thinking; Output Findings Directly)
1. {{QUESTION_OR_RISK_1}}
2. {{QUESTION_OR_RISK_2}}
3. {{QUESTION_OR_RISK_3}}

## Output Requirements
- Answer items 1/2/3 in order without skipping secondary items; cite verbatim `file:line`, impact, and concrete fix.
- Classify into: Blocker / Improvement / Verified Safe; never guess without evidence.
```

```markdown
## 背景与审查范围
- 核心入口：{{ENTRY_FILES}}
- 直接上下游调用方（须核对调用契约与状态一致性）：{{RELATED_FILES}}
- 读盘边界：只读分析，仅按需精准读取相关切片，不做全仓扫读。

---

## 请逐条编号直接作答（规划留在内部交错思考，正文不先写长计划）
1. {{QUESTION_OR_RISK_1}}
2. {{QUESTION_OR_RISK_2}}
3. {{QUESTION_OR_RISK_3}}

## 输出要求
- 严格按 1/2/3 编号逐项输出，每条附真实 `文件:行号` 证据、影响面与具体改法。
- 区分：阻断级风险 / 需改进项 / 已核实无问题项；无证据不猜测。
```
