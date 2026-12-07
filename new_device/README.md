# 新设备初始化

拿到新设备时，按「前置软件安装 → 通用配置 → 所用 AI 工具目录」顺序手动完成初始化。

## 0. 前置软件安装

仅列出与本目录配置直接对应的前置工具（各项目语言运行时在 [../new_project/README.md](../new_project/README.md) 按技术栈准备）：

| 级别 | 工具 | 对应后续配置 |
| --- | --- | --- |
| **必装** | **Git** | 拉取本仓、配置 `~/.gitignore_global` 与个人/公司邮箱身份 |
| **必装** | **所选 AI 工具本体** | Claude Code / Codex / Cursor / Antigravity 至少其一 |
| **可选** | **uv** | 仅在需要配置设备级 `uv.toml` PyPI 镜像时安装 |

安装 Git 后拉取本仓库：

```bash
git clone https://github.com/minganx/ai-dev-kit.git
cd ai-dev-kit
```

## 1. 必装 vs 可选配置总览

| 级别 | 模块 | 说明 | 来源 / 指南 |
| --- | --- | --- | --- |
| **必装** | Git 全局忽略 | 过滤操作系统、编辑器、缓存与 AI 本机私有状态等跨项目噪音 | [shared/git/gitignore_global](shared/git/gitignore_global) |
| **必装** | 通用规则底座 | 写入所用 AI 工具的原生全局规则路径（稳定底座，极低频变动） | [shared/AGENTS.md](shared/AGENTS.md) |
| **必装** | 关闭 AI Commit Attribution | 避免工具在提交中自动注入 `Co-authored-by` 署名 | 见各工具 README |
| **可选** | 工具专属规则 | 针对各工具能力与默认倾向差异的精简规则（与底座物理隔离） | 见各工具目录下 `rules.md` / `rules.mdc` |
| **可选** | `uv` 全局镜像 | 仅设备级配置，不写入任何项目 `pyproject.toml` | [shared/uv/uv.toml](shared/uv/uv.toml) |
| **可选** | 推荐工具清单（MCP / CLI / Skill） | 按需查阅官方入口，全局仅建议常驻轻量文档类 MCP | [../README.md#推荐工具清单](../README.md#推荐工具清单) |

> 本仓库不维护全局 Skill 和用户级 Ruff 配置：所有 Skill 与 Ruff 规则归属各项目自身（见 [../new_project/README.md](../new_project/README.md)）。

## 2. 通用配置步骤

### [必装] Git 全局忽略

macOS / Linux：

```bash
cp new_device/shared/git/gitignore_global ~/.gitignore_global
git config --global core.excludesFile ~/.gitignore_global
```

Windows PowerShell：

```powershell
Copy-Item new_device/shared/git/gitignore_global "$HOME/.gitignore_global"
git config --global core.excludesFile "$HOME/.gitignore_global"
```

### [可选] `uv` 全局 PyPI 镜像

确认已安装 `uv` 后执行：

macOS / Linux：

```bash
mkdir -p ~/.config/uv
cp new_device/shared/uv/uv.toml ~/.config/uv/uv.toml
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$env:APPDATA\uv" | Out-Null
Copy-Item new_device/shared/uv/uv.toml "$env:APPDATA\uv\uv.toml"
```

## 3. 按工具初始化

先完成对应 AI 工具本体安装，再进入各自目录按 `README.md` 操作：

- [Claude Code](claude/README.md)
- [Codex](codex/README.md)
- [Cursor](cursor/README.md)
- [Antigravity](antigravity/README.md)

## 4. 两层全局规则隔离机制

为兼顾「跨工具底座一致」与「各工具/模型差异指令可跨设备复用、且互不覆盖」：

- **通用底座（`new_device/shared/AGENTS.md`）**：存放四家完全通用的稳定底线；更新时直接覆盖对应底座文件。
- **工具专属规则（`new_device/<工具>/rules.*`）**：存放针对某款工具或模型的专属约束；在支持多文件规则的工具中（Claude Code、Cursor、Antigravity）落到独立文件，与底座物理隔离；Codex 为单文件工具，更新底座时与专属规则拼接写入。

### 一键查阅与对比完整生效规则（只读）

```bash
# 查看仓库中指定 Agent 的完整规则正文（底座 + 工具专属）
python3 scripts/show_agent_rules.py claude
python3 scripts/show_agent_rules.py antigravity --project /path/to/project --include-skills

# 快速对比四家 Agent 的规则文件清单、行数与字节数
python3 scripts/show_agent_rules.py --all --summary

# 核查本机实际已落盘的规则（WSL 下可用 --home /mnt/c/Users/<用户名> 查看 Windows 侧）
python3 scripts/show_agent_rules.py --all --source installed --summary
```
