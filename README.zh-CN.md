# Model Prompt Profiles · 分模型提示词优化规则库

[![Validate Profiles](https://github.com/arrry-07/model-prompt-profiles/actions/workflows/validate.yml/badge.svg)](https://github.com/arrry-07/model-prompt-profiles/actions/workflows/validate.yml)
[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-orange.svg)](LICENSE)

[English](README.md) | **简体中文**

一套跨宿主的源码可用 **Agent Skill** 与机读真源（`profiles.json` v3），用于实现 **「一个具体型号 = 一套独立优化规则」** 的提示词改写与运行时护栏，原生提供**中英文双语规则与模板**。

不同模型的能力特性与常见退化模式完全不同：DeepSeek-V4.1-Flash 遇到“请一步步深度思考”容易陷入犹豫打转；Kimi-K3.2-Flash 在开放提示下倾向过度解释；Gemini 4 已弃用 `temperature/top_p/top_k` 且写长方案默认过简；GPT-6.3 Astra 套用旧版 GPT-5 冗长脚手架反而拖慢表现。

本项目坚持三条底线：
1. **严格按具体型号独立匹配**：绝不用同一套通用提示词硬套所有模型，绝不把 `GPT-5`、`DeepSeek-R1`、`Gemini Hydrogen` 错配到其他型号，也绝不把 `M4 MacBook`、`Neon Postgres`、`Sol 钱包` 等同名技术词误判为目标模型。
2. **风格规则与行为护栏物理分离**：`profiles.json` v3 将 `style_rules` 与 `guardrail_rules` 分开存放，下游插件关闭“追加模型专属行为约束”时可彻底不注入护栏，避免指令打架。
3. **证据分层**：每套规则都必须经一手官方文档与社区实战核实，明确区分「官方建议」与「社区/实证经验」，拒绝凭空编造泛泛套话。

## 首批覆盖的 9 个具体型号（v3）

| 档案 ID | 具体型号 | 核心发力点 | 重点规避的退化坑 | 详细依据与双语模板 |
| --- | --- | --- | --- | --- |
| `deepseek-v4.1-flash` | DeepSeek-V4.1-Flash (1214/1017) | 552B MoE CED、1M 全局压缩 KV 缓存、自反馈 RL 编码 | 过度思考、犹豫打转、CoT 催促反降质 | [deepseek.md](references/deepseek.md) |
| `gpt-6.3-astra` | GPT-6.3 Astra | 高难后端工程、跨模块排障、高自主持久化 | 旧版 GPT-5 脚手架冗余、过度防御式 `try/catch` | [gpt-codex.md](references/gpt-codex.md) |
| `gpt-6.2-sol` | GPT-6.2 Sol | 短平快日常单模块后端修改 | 过度防御兜底、背景过长与范围失控 | [gpt-codex.md](references/gpt-codex.md) |
| `kimi-k3.2-flash` | Kimi-K3.2-Flash | 高频低延迟文本抽取与轻量执行 | 官方指出的过度解释/废话倾向、删改测试走捷径 | [kimi.md](references/kimi.md) |
| `kimi-k3.1-pro` | Kimi-K3.1-Pro | 3T 级旗舰规划、Preserved Thinking 常开 | 长程自主下做未要求假设、删改测试 | [kimi.md](references/kimi.md) |
| `minimax-m4` | MiniMax-M4 | 2.74T/66B MoE、常开交错思考、架构找错 | 同段多问漏次要项、跨文件联动盲区 | [minimax-m4.md](references/minimax-m4.md) |
| `gemini-4-neon` | Gemini 4 Neon | 规划/复杂重构、1M + 95% 隐式前缀缓存 | 顺从阿谀、默认过简省略、传已弃用采样参数 | [gemini.md](references/gemini.md) |
| `gemini-helium` | Gemini Helium | 高频编码、UI、并行摸底、288 DPI PDF 与自动视频 | 估算行号、冗长背景拖慢 | [gemini.md](references/gemini.md) |
| `gemini-4-carbon` | Gemini 4 Carbon | 罕见极难深度验证（最高 `high`，无 `xhigh`） | 缺少已排除假设与不变式导致慢绕圈 | [gemini.md](references/gemini.md) |

## 生态联动

- **跨宿主 Agent Skill（本仓库）**：直接装进 Claude Code / Codex / Antigravity / Cursor，写提示词或改写草稿时自动按目标型号加载对应规则。
- **Orca 桌面端一键改写插件**：[orca-prompt-booster](https://github.com/arrry-07/orca-prompt-booster) — 聊天框发送键旁一键原地改写，内置本仓同步的 9 型号双语档案与「模型适配」设置面板（7 项可调参数），支持热读取本地自定义 `profiles.json`。
- **Antigravity Powertools**：[agy-powertools PR #881](https://github.com/WhiteBr1ck/agy-powertools/pull/881) — 在 Antigravity Beta Prompt Enhancer 中复用同一套规则结构与参数。

## 安装使用

### 1. 作为 Agent Skill 安装

方式一 — 使用通用 `skills` CLI：

```bash
npx skills add arrry-07/model-prompt-profiles
```

方式二 — 直接克隆到对应宿主的技能目录：

```bash
# Claude Code（macOS / Linux）
git clone https://github.com/arrry-07/model-prompt-profiles ~/.claude/skills/model-prompt-profiles

# Codex（macOS / Linux）
git clone https://github.com/arrry-07/model-prompt-profiles ~/.codex/skills/model-prompt-profiles

# Antigravity（macOS / Linux）
git clone https://github.com/arrry-07/model-prompt-profiles ~/.gemini/config/skills/model-prompt-profiles

# 项目级通用目录（Cursor 等）
git clone https://github.com/arrry-07/model-prompt-profiles .agents/skills/model-prompt-profiles
```

Windows PowerShell 下将 `~` 替换为 `$HOME`（例如 `git clone https://github.com/arrry-07/model-prompt-profiles "$HOME/.codex/skills/model-prompt-profiles"`）。

### 2. 可选：为 Codex / Claude Code 挂载运行时动态护栏 Hook

[scripts/model_profile_hook.py](scripts/model_profile_hook.py) 仅依赖 Python 3.9+ 标准库，在 `UserPromptSubmit` 阶段识别当前会话实际使用的型号，按输入语言自动选用中文或英文护栏（可用 `MODEL_PROMPT_PROFILES_LANG=zh|en` 强制指定），每会话（及中途切模型、上下文压缩后）**单次注入**，状态文件仅保存在当前用户私有目录，不污染常驻系统提示词。

在 `~/.codex/hooks.json` 或 `~/.claude/settings.json` 的 `UserPromptSubmit` 中添加：

```json
{
  "type": "command",
  "command": "python3 -B /absolute/path/to/model-prompt-profiles/scripts/model_profile_hook.py codex",
  "timeout": 5
}
```

- Claude Code 将末尾参数改为 `claude`。
- Windows 下建议写 `python -B <你的用户目录>/.codex/skills/model-prompt-profiles/scripts/model_profile_hook.py codex`（展开为完整绝对路径，避免子进程不展开 `~`）。
- 可通过环境变量 `MODEL_PROMPT_PROFILES` 指定自定义 `profiles.json` 路径。

### 3. 让桌面端插件热读取本地副本（可选）

在 **Prompt Booster for Orca**（设置 → 模型适配）或 **agy-powertools** 中填写自定义 `profiles.json` 路径，或导出环境变量 `MODEL_PROMPT_PROFILES`，修改本地规则文件后即可零重启热生效。

## 本地校验、同步检查与测试

零第三方依赖（Python 3.9+）：

```bash
python -B -X utf8 scripts/validate_profiles.py
python -B -X utf8 -m unittest discover -s tests -p "test_*.py" -v
python -B -X utf8 scripts/sync_check.py   # 可选：校验同级插件仓库的内置档案同步状态
```

## 欢迎贡献新模型档案

欢迎通过 PR 补充 Claude 4.x、Qwen 3.x、GLM、Llama 等其他具体型号！请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [CHANGELOG.md](CHANGELOG.md)。

## 许可证

自当前版本起采用 [PolyForm Noncommercial License 1.0.0](LICENSE)（版权声明见 [NOTICE](NOTICE)）。

- **允许（免费）**：个人学习、研究、实验、业余爱好及其他非商业用途。
- **商用与转售**：商业使用、付费分发、上架收费或闭源商用集成均需联系版权所有者（`arrry-07`）另行取得商业授权（可通过 GitHub Issue 联系）。
- **历史提交说明**：本次变更前已发布的 MIT 历史提交，对其既得副本仍按原 MIT 协议有效。
