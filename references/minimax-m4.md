# MiniMax-M4 Prompt Rules & Templates

> Profile ID: `minimax-m4` · Updated: 2026-12-26 · Scope: `MiniMax-M4` architecture analysis, cross-module debugging, and structured engineering reviews.

## 1. Evidence (Official vs. Community)

**Official Sources** (MiniMax-M4 documentation & technical release notes):
1. **Architecture & Always-On Interleaved Thinking**: 2.74T total / 66B active MoE, 1M context window, 512K max output, Always-On Interleaved Reasoning (`low` / `medium` / `high` / `xhigh` / `max`). The model alternates between thinking and tool feedback rather than guessing everything up front, and defaults to rich prose unless an output shape is declared.
2. **Prompt Structure Best Practices**:
   - Separate large background blocks from instructions with `---` horizontal rules.
   - Replace vague verbs ("take a look", "check this") with concrete, verifiable actions.
   - Explicitly specify output format (`diff` / table / JSON / numbered checklist).
   - Use a **two-step workflow**: concise structured plan → targeted diff or evidence-backed findings + regression checks.
3. **Preserve Reasoning & Tool History**: Do not strip intermediate reasoning/tool turns inside multi-turn tool loops.
4. **Sampling Defaults**: Control depth via reasoning effort rather than forcing extreme low temperatures.

**Community & Empirical Findings**:
1. **Separate Multi-Question Prompts onto Numbered Lines**: Packing 2–3 questions into one paragraph frequently causes MiniMax to answer the first and skip secondary items.
2. **Counter Implicit Cross-File Blindness**: Explicitly list related upstream/downstream modules or callers when requesting refactors or impact reviews.
3. **Bound File Reads**: Instruct targeted slice reads instead of unbounded repository scans so multi-turn loops stay focused and quota-efficient.

## 2. Reusable Templates — Architecture / Risk Audit (English / 中文)

```markdown
## Review Scope
- Entry files: {{ENTRY_FILES}}
- Related upstream/downstream callers (verify cross-file impact explicitly): {{RELATED_FILES}}
- Reading boundary: read only relevant slices from the files above; avoid unbounded full-repo scans.

---

## Numbered Audit Questions (answer every item explicitly; skip none)
1. {{QUESTION_OR_RISK_1}}
2. {{QUESTION_OR_RISK_2}}
3. {{QUESTION_OR_RISK_3}}

## Output Requirements
- Provide a brief verification plan first, then answer items 1/2/3 in order with regression check recommendations.
- Back every finding with verbatim `file:line` evidence and classify as: Blocker / Improvement / Verified Clean.
```

```markdown
## 审查对象与范围
- 核心入口：{{ENTRY_FILES}}
- 关联上下游调用方（请显式核对联动关系）：{{RELATED_FILES}}
- 读盘边界：仅按需精准读取上述相关代码切片，不做无边界全仓扫读。

---

## 请逐条编号核查并回应（每项独立作答，不得遗漏）
1. {{QUESTION_OR_RISK_1}}
2. {{QUESTION_OR_RISK_2}}
3. {{QUESTION_OR_RISK_3}}

## 输出要求
- 先给简短核查计划，再按 1/2/3 编号逐项输出结论与回归检查建议。
- 每条结论必须附真实 `文件:行号` 证据，区分：阻断级风险 / 需改进项 / 已核实无问题项。
```
