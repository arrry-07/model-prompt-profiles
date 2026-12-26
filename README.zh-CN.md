# Model Prompt Profiles · 分模型提示词优化规则库

[English](README.md) | **简体中文**

一套跨宿主的开源 **Agent Skill** 与机读真源（`profiles.json`），用于实现 **「一个具体型号 = 一套独立优化规则」** 的提示词改写与运行时护栏。

不同模型的能力特性与常见退化模式完全不同：DeepSeek-V4.1-Flash 遇到“请一步步深度思考”容易陷入犹豫打转；Kimi-K3.2-Flash 在开放提示下倾向过度解释；Gemini 4 已弃用 `temperature/top_p/top_k` 且写长方案默认过简；GPT-6.3 Astra 套用旧版 GPT-5 冗长脚手架反而拖慢表现。

本项目坚持两条底线：
1. **严格按具体型号独立匹配**：绝不用同一套通用提示词硬套所有模型，也绝不把 GPT-5 规范错配给 GPT-6.2 Sol / 6.3 Astra，或把 Kimi K3.2 Flash 与 K3.1 Pro 混为一谈。
2. **证据分层**：每套规则都必须经一手官方文档与社区实战核实，明确区分「官方建议」与「社区/实证经验」，拒绝凭空编造泛泛套话。

## 首批覆盖的 9 个具体型号（v2）

| 档案 ID | 具体型号 | 核心发力点 | 重点规避的退化坑 | 详细依据与模板 |
| --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash` | DeepSeek-V4.1-Flash (1214/1017) | 552B MoE CED、1M 全局压缩 KV 缓存、自反馈 RL 编码 | 过度思考、犹豫打转、CoT 催促反降质 | [deepseek.md](references/deepseek.md) |
| `gpt-6.3-astra` | GPT-6.3 Astra | 高难后端工程、跨模块排障、高自主持久化 | 旧版 GPT-5 脚手架冗余、过度防御式 `try/catch` | [gpt-codex.md](references/gpt-codex.md) |
| `gpt-6.2-sol` | GPT-6.2 Sol | 短平快日常单模块后端修改 | 过度防御兜底、背景过长与范围失控 | [gpt-codex.md](references/gpt-codex.md) |
| `kimi-k3.2-flash` | Kimi-K3.2-Flash | 高频低延迟文本抽取与轻量执行 | 官方指出的过度解释/废话倾向、删改测试走捷径 | [kimi.md](references/kimi.md) |
| `kimi-k3.1-pro` | Kimi-K3.1-Pro | 3T 级旗舰规划、Preserved Thinking 常开 | 长程自主下做未要求假设、删改测试 | [kimi.md](references/kimi.md) |
| `minimax-m4` | MiniMax-M4 | 2.74T/66B MoE、常开交错思考、架构找错 | 同段多问漏次要项、跨文件联动盲区、快烧额度 429 | [minimax-m4.md](references/minimax-m4.md) |
| `gemini-4-neon` | Gemini 4 Neon | 规划/复杂重构、1M + 95% 隐式前缀缓存 | 顺从阿谀、默认过简省略、传已弃用采样参数 | [gemini.md](references/gemini.md) |
| `gemini-helium` | Gemini Helium | 高频编码、UI、并行摸底、288 DPI PDF 与自动视频 | 估算行号、冗长背景拖慢 | [gemini.md](references/gemini.md) |
| `gemini-4-carbon` | Gemini 4 Carbon | 罕见极难深度验证（最高 `high`，无 `xhigh`） | 缺少已排除假设与不变式导致慢绕圈 | [gemini.md](references/gemini.md) |

> 未收录或旧代型号（如 `GPT-5 Turbo`、`Gemini Hydrogen`）会严格返回未命中，按调用方配置退回通用改写，绝不串配到其他型号。

## 生态联动

- **跨宿主 Agent Skill（本仓库）**：直接装进 Claude Code / Codex / Antigravity / Cursor，写提示词或改写草稿时自动按目标型号加载对应规则。
- **Orca 桌面端一键改写插件**：[orca-prompt-booster](https://github.com/arrry-07/orca-prompt-booster) — 聊天框发送键旁一键原地改写，内置本仓同步的 9 型号档案与「模型适配」设置面板（7 项可调参数），支持热读取本地自定义 `profiles.json`。
- **Antigravity Powertools**：[agy-powertools PR #881](https://github.com/WhiteBr1ck/agy-powertools/pull/881) — 在 Antigravity Beta Prompt Enhancer 中复用同一套规则结构与参数。

## 安装使用

### 1. 作为 Agent Skill 安装

克隆到对应宿主的技能目录即可：

```bash
# Claude Code
git clone https://github.com/arrry-07/model-prompt-profiles ~/.claude/skills/model-prompt-profiles

# Codex
git clone https://github.com/arrry-07/model-prompt-profiles ~/.codex/skills/model-prompt-profiles

# Antigravity
git clone https://github.com/arrry-07/model-prompt-profiles ~/.gemini/config/skills/model-prompt-profiles

# 项目级通用目录（Cursor 等）
git clone https://github.com/arrry-07/model-prompt-profiles .agents/skills/model-prompt-profiles
```

### 2. 可选：为 Codex / Claude Code 挂载运行时动态护栏 Hook

[scripts/model_profile_hook.py](scripts/model_profile_hook.py) 仅依赖 Python 3.9+ 标准库，在 `UserPromptSubmit` 阶段识别当前会话实际使用的型号，每会话（及中途切模型时）**单次注入**该型号的精简执行护栏，不污染常驻系统提示词。

在 `~/.codex/hooks.json` 或 `~/.claude/settings.json` 的 `UserPromptSubmit` 中添加：

```json
{
  "type": "command",
  "command": "python -B /path/to/model-prompt-profiles/scripts/model_profile_hook.py codex",
  "timeout": 5
}
```

Claude Code 将末尾参数改为 `claude`。可通过环境变量 `MODEL_PROMPT_PROFILES` 指定自定义 `profiles.json` 路径。

## 本地校验与测试

零第三方依赖（Python 3.9+）：

```bash
python -B scripts/validate_profiles.py
python -B -m unittest discover -s tests -p "test_*.py"
```

## 欢迎贡献新模型档案

欢迎通过 PR 补充 Claude 4.x、Qwen 3.x、GLM、Llama 等其他具体型号！请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)：每个 PR 需针对具体型号、明确区分官方/社区来源，并通过 `validate_profiles.py` 与防串配单测。

## 许可证

[MIT](LICENSE)。
