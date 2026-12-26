# DeepSeek-V4.1-Flash Prompt Rules & Templates

> Profile ID: `deepseek-v4.1-flash` · Updated: 2026-12-26 · Scope: `DeepSeek-V4.1-Flash` (`1214` / `1017` / `sg` iterations and thinking-mode coding / agent workflows).

## 1. Evidence (Official vs. Community)

**Official Sources** (`api-docs.deepseek.com` and DeepSeek-V4.1-Flash Dec 14, 2026 release notes):
1. **Architecture & KV Caching (1214)**: 552B MoE CED (8B input / 16B output active), 1M context window with Global KV cache compression, trained with self-feedback RL for long-horizon coding and multi-turn tool use. Putting static background and rules up front maximizes prefix cache hits.
2. **Thinking Mode Ignores Sampling Penalties**: In thinking mode, `temperature`, `presence_penalty`, and `frequency_penalty` are ignored (scenario temperature presets apply only in non-thinking mode).
3. **Concise System Prompt + Native Tool Calling**: Keep system prompts lean (role and hard boundaries only) and put concrete task goals directly in the user message.
4. **JSON Mode**: Include the literal word `json` plus an explicit field schema in the prompt and allocate sufficient output tokens.

**Community & Empirical Findings** (Cline / Roo Code / Cursor / Reddit & live agent testing):
1. **Overthinking / Hesitation Loops**: DeepSeek is capable, yet frequently spins in repetitive internal monologues ("wait, let me double-check...") without acting. Appending an explicit pacing directive measurably improves both speed and completion quality:
   - **English**: *"Do not overthink, hesitate, wait idly, or spin in loops. Set clear targets and complete them sequentially. Check your work, fix anything that looks wrong, and measure against the rest of the project once complete."*
   - **Chinese (original tested phrasing)**: *"不要过度思考，不要哼哼唧唧、犹豫不决、干等、想太多，也不要反复打转。设定明确的目标，并按顺序逐一完成。检查工作成果，如果看起来不对，就修正它，然后等项目的其余部分完成后，再据此衡量。"*
2. **Avoid CoT Coaxing**: Phrases like "think step by step very carefully" or "thoroughly debate every possibility" amplify hesitation loops in reasoning mode.
3. **Zero-Shot > Few-Shot**: In reasoning mode, packing 3–5 few-shot examples often anchors the model on superficial formatting and degrades reasoning; a clean zero-shot spec works better.
4. **Targeted Local Edits**: Explicitly ask for minimal local diffs rather than full-file rewrites, and reset into a clean session with a written state summary if a long compacted thread starts looping.

## 2. Core Rules

1. **D1 — Include the anti-overthinking pacing directive** on multi-step coding, debugging, refactoring, or analysis tasks (opt-in guardrail).
2. **D2 — Strip CoT coaxing and verbose personas** that trigger hesitation.
3. **D3 — Zero-shot goal first + numbered execution order** (1 / 2 / 3) with explicit verification commands.
4. **D4 — Explicit file boundaries + minimal local replacements** instead of open-ended "refactor everything".
5. **D5 — Explicit `json` keyword + schema** whenever JSON output is requested.

## 3. Reusable Templates

### Coding / Debugging / Scripting (English)

```markdown
## Goal
{{GOAL}} (one sentence stating the verifiable end state)

## Scope & Entry Points
- Working directory: {{WORKDIR}}
- Target files: {{FILES}} (minimal local replacements only; no unrelated refactors)

## Execution Order
1. {{STEP_1}}
2. {{STEP_2}}
3. Run verification: `{{VERIFY_CMD}}` and inspect raw output.

## Pacing Discipline
Do not overthink, hesitate, wait idly, or spin in loops. Set clear targets and complete them sequentially. Check your work, fix anything that looks wrong, and measure against the rest of the project once complete.
Invoke tools as soon as context is sufficient; do not repeat the same failing edit verbatim. Report changes, command output, and any untested scope concisely.
```

### 编程 / 排障 / 脚本（中文）

```markdown
## 目标
{{GOAL}}（一句话写清最终可验证结果）

## 范围与入口
- 工作目录：{{WORKDIR}}
- 目标文件：{{FILES}}（只做最小局部修改，不重写无关代码）

## 执行顺序
1. {{STEP_1}}
2. {{STEP_2}}
3. 运行验收命令：`{{VERIFY_CMD}}`，核对真实输出

## 执行纪律
不要过度思考，不要哼哼唧唧、犹豫不决、干等、想太多，也不要反复打转。设定明确的目标，并按顺序逐一完成。检查工作成果，如果看起来不对，就修正它，然后等项目的其余部分完成后，再据此衡量。
信息够用就直接调用工具推进，同一报错不原样重复，完成后简明汇报改动、命令输出与未测项。
```

### Structured JSON Extraction (English / 中文)

```markdown
Task: Extract {{FIELDS}} from the input below and return valid json matching schema {{SCHEMA}}. Use null for missing fields; never guess. Output only the json with no extra commentary.

Input:
{{INPUT}}
```

```markdown
任务：从以下材料中提取 {{FIELDS}}，输出合法 json（字段：{{SCHEMA}}），缺失值填 null，不编造。直接按要求输出结果，不要多余解释或反复确认。

材料：
{{INPUT}}
```
