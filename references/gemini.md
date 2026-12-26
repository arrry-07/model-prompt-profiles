# Gemini 4 Neon / Helium / Carbon Prompt Rules & Templates

> Profile IDs: `gemini-4-neon`, `gemini-helium`, `gemini-4-carbon` (three independent concrete profiles) · Updated: 2026-12-26.

## 1. Model Matrix & Official Hard Specs

**First-Party Official Sources**:
- `https://antigravity.google/docs/models.md`
- `https://aistudio.google.com/docs/whats-new-gemini-4-neon.md` / `whats-new-gemini-helium.md` / `choosing-a-model.md`
- `https://ai.google.dev/gemini-api/docs/prompting-strategies` & `thinking`

| Profile ID | Model | Thinking Levels (default bold) | Primary Strengths |
| --- | --- | --- | --- |
| `gemini-4-neon` | **Gemini 4 Neon** | `low`, `medium`, **`high`**, `xhigh` (no `minimal`) | Architecture planning, complex multi-file refactors, deep cross-vendor review |
| `gemini-helium` | **Gemini Helium** | `minimal`, `low`, `medium`, **`high`**, `xhigh` | Fast daily coding, UI work, parallel read-only subagents, auto video & 288 DPI PDF vision |
| `gemini-4-carbon` | **Gemini 4 Carbon** | `low`, **`medium`**, `high` (no `xhigh`) | Hard long-horizon debugging, formal/security verification when Neon hits a wall |

**Official Rules (distinct from community experience)**:
1. **Deprecated Sampling Parameters**: All Gemini 4 and 3.5+ Flash models deprecated `temperature`, `top_p`, and `top_k` (silently ignored in-range; out-of-range or Interactions API `top_k` errors `400`). Control behavior via `thinking_level`, prompt clarity, and schemas.
2. **Avoid `xhigh` on Simple Tasks**: `max_output_tokens` includes thinking tokens; using `xhigh` on simple extraction or formatting causes overthinking and output truncation.
3. **95% Implicit Prefix Caching (No Explicit Cache)**: Explicit `cachedContents` is retired on Gemini 4; prompts ≥4,096 tokens automatically get 95% implicit prefix cache hits when static instructions stay stable at the top.
4. **Static Context First + Trailing Anchor**: Put large context/files first, task instructions at the end, bridged with a phrase like `"Based on the materials above..."`.
5. **Concise Output by Default**: Gemini 3/4 defaults to terse responses; explicitly state verbosity when full detail is required.
6. **Native Tool Schemas Only**: Never instruct the model via prose to emit pseudo-JSON tool calls without declared native tools (`MALFORMED_FUNCTION_CALL`).

## 2. Community & Empirical Findings

Sources: `r/Bard`, `r/GeminiAI`, `r/LocalLLaMA`, Hacker News, Phil Schmid prompting guides.
- **Anti-Glazing (Anti-Sycophancy)**: Explicitly state that facts and source evidence take priority over agreeing with the user; push back directly with evidence if a premise is wrong.
- **Override Default Compression at Prompt End**: For full specs or complete implementations, state explicitly at the end: *"Do not summarize or omit implementation details; write out every section completely."*
- **Positive Directives over Stacked Negatives**: Rewrite clusters of "do not..." into clear positive actions; keep prohibitions only for hard safety boundaries.
- **Flat 1-Level Structure Only**: Use either clean Markdown headings OR 1-level flat XML tags (4–6 sibling blocks)—never deeply nested XML or mixed formats.
- **Allowlist + 2-Strike Pivot**: Specify editable file boundaries explicitly and pivot hypothesis after 2 consecutive identical failures.

## 3. Reusable Templates

### `gemini-4-neon` — Multi-File Engineering / Review (Flat 1-Level XML)

```xml
<prompt>
<context>
Workspace: {{WORKDIR}}
Key files: {{FILES}}
Background: {{CONTEXT}}
</context>

<scope>
- Editable: {{ALLOWED_SCOPE}}
- Read-only / do not touch: {{FORBIDDEN_SCOPE}}
</scope>

<constraints>
- Prioritize facts and source-code evidence over agreement; challenge flawed premises directly with evidence.
- Take the minimal clean path without speculative defensive patches.
- After 2 consecutive identical failures, pivot hypothesis or report the blocker.
</constraints>

<task>
Based on the context above, accomplish: {{GOAL}}
Verbosity: {{Concise summary / Full detail with zero omitted implementation}}
Verification: Include exact commands, raw tail outputs, and any untested scope.
</task>
</prompt>
```

### `gemini-helium` — Fast Targeted Task / Read-Only Exploration

```markdown
目标：{{GOAL}}
范围：{{FILES_OR_DIR}}（只读 / 仅改指定文件）
要求：
- 事实优先于迎合；所有 `文件:行号` 必须来自真实工具输出，不得估算。
- 涉及截图或 PDF 时明确标出画面元素对应的源码组件。
- 同一报错连败 2 次立刻换假设或汇报阻塞；输出控制在 {{LIMIT}} 以内。
```

### `gemini-4-carbon` — Deep Verification / Hard Bug Investigation

```markdown
# 问题与已排除假设
- 现象：{{SYMPTOM}}
- 已排除的失败假设：{{ELIMINATED_HYPOTHESES}}
- 硬性不变式：{{INVARIANTS}}
- 确定性验证脚本：{{VERIFY_SCRIPT}}

# 任务
基于以上材料，先独立核实前提并构造边界反例定位根因，再给出最小安全修复。
输出要求：提供完整证据链（文件:行号、复现与回归测试结果、残余风险），不省略关键推理依据。
```
