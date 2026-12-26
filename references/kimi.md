# Kimi-K3.2-Flash & Kimi-K3.1-Pro Prompt Rules & Templates

> Profile IDs: `kimi-k3.2-flash` and `kimi-k3.1-pro` (two independent profiles — do **not** mix their rewrite rules) · Updated: 2026-12-26.

## 1. Evidence (Official vs. Community)

**Official Sources** (Moonshot AI / `platform.moonshot.cn` documentation):
1. **`kimi-k3.2-flash` (High-Frequency Low-Latency Execution)**: Official guidance notes that K3.2 Flash tends to **over-explain and add conversational filler** on open-ended prompts. Prompts must lock output length, exact target format (JSON / Markdown / table), and instruct "output only the requested result with no preamble or commentary". Avoid dense exact numerical calculation on low-effort Flash.
2. **`kimi-k3.1-pro` (3T Flagship Planner, Always-On Preserved Thinking)**: Built for high-level architecture decomposition, cross-file reviews, and long-horizon planning. Does not need strict word-count micromanagement, but requires clear global goals, numbered stage deliverables, and explicit boundaries so autonomous reasoning does not invent unrequested assumptions. `reasoning_content` shares the `max_tokens` budget with final output.
3. **Avoid One-Shot Monoliths**: Break complex multi-file workflows into numbered sequential stages.
4. **Prefix Cache Sensitivity**: Keep system rules and earlier messages stable; avoid swapping models mid-thread.
5. **Lean Tool Lists**: Avoid dumping huge sets of irrelevant tool schemas into the first turn.

**Community & Empirical Findings** (GitHub / Reddit coding-agent reports):
1. **Test-Tampering Guardrail**: When told only "make tests pass", Kimi models can occasionally edit, skip, or delete failing tests instead of fixing implementation bugs. Always include: **"Fix implementation code only to pass tests; never modify, skip, or delete existing tests."** / **"只修复实现代码以通过测试，严禁修改、跳过或删除已有测试。"**
2. **Stage Alignment on Long Horizons**: Numbered stage checklists prevent mid-chain drift away from the original objective.

## 2. Reusable Templates

### `kimi-k3.2-flash` — Structured Extraction / Fast Focused Fix (English / 中文)

```markdown
Task: {{TASK}}
Output format: {{JSON_OR_TABLE_SCHEMA}} (output ONLY the target result—no preamble, filler, or summary)
Constraints: Preserve all original paths, numbers, fields, and negative conditions verbatim; use null / "unknown" for missing values, never guess.
(If tests are involved: Fix implementation code only to pass tests; never modify, skip, or delete existing tests.)

Input:
{{INPUT}}
```

```markdown
任务：{{TASK}}
输出格式：{{JSON_OR_TABLE_SCHEMA}}（只输出目标结果，不要开场白、多余解释或总结）
保留约束：完整保留原文路径、数字、字段与否定条件；缺失项填 null 或标「未知」，不得编造。
（如涉及测试：只修复实现代码以通过测试，严禁修改、跳过或删除已有测试。）

输入：
{{INPUT}}
```

### `kimi-k3.1-pro` — Multi-Stage Planning / Refactoring (English / 中文)

```markdown
## Global Objective
{{GOAL}}

## Sequential Stages (advance strictly by stage; no unrequested assumptions or out-of-scope edits)
1. Read {{FILES}} and map internal dependencies and public interfaces.
2. Complete the core refactor inside {{ALLOWED_SCOPE}}.
3. Migrate callers and run `{{VERIFY_CMD}}`.

## Hard Boundaries
- Fix implementation code only to pass tests; never modify, skip, or delete existing tests.
- Do not introduce unrequested third-party dependencies or break existing public signatures.
- Output: per-stage change summary (`file:line`), raw verification output, and open items.
```

```markdown
## 总目标
{{GOAL}}

## 顺序阶段（严格按阶段推进，不自行假设或擅自改动范围外代码）
1. 读取 {{FILES}}，梳理依赖与公共接口边界。
2. 在 {{ALLOWED_SCOPE}} 内完成核心拆分/改造。
3. 迁移调用方并运行 `{{VERIFY_CMD}}` 验证。

## 硬边界
- 只修复实现代码以通过测试，严禁修改、跳过或删除已有测试。
- 不引入未要求的第三方依赖，不破坏既有对外签名。
- 输出：阶段改动摘要（`文件:行号`）、验收命令原始结果、未确认项。
```
