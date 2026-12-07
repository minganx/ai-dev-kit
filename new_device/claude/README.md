# Claude Code 新设备初始化

> 前置：先完成 Claude Code 本体安装与登录认证。

## 目标路径

| 级别 | 作用 | 目标路径 |
| --- | --- | --- |
| **必装** | 通用规则底座 | `~/.claude/CLAUDE.md` |
| **必装** | 关闭 Commit/PR Attribution | `~/.claude/settings.json` |
| **可选** | Claude 专属规则（独立文件，不被底座覆盖） | `~/.claude/rules/claude.md` |
| **可选** | 全局 MCP | 由 `claude mcp` 原生管理 |

## 必装步骤

### 1. 写入通用规则底座

macOS / Linux：

```bash
mkdir -p ~/.claude
cp new_device/shared/AGENTS.md ~/.claude/CLAUDE.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.claude" | Out-Null
Copy-Item new_device/shared/AGENTS.md "$HOME/.claude/CLAUDE.md"
```

### 2. 关闭 `Co-authored-by` 与 PR Attribution

在 `~/.claude/settings.json` 中合并以下字段（旧键 `includeCoAuthoredBy` 已废弃）：

```json
{
  "attribution": {
    "commit": "",
    "pr": "",
    "sessionUrl": false
  }
}
```

## 可选步骤

### 1. 写入 Claude 专属规则

Claude Code 原生加载 `~/.claude/rules/*.md`（无 `paths` frontmatter 时全局常驻），与 `~/.claude/CLAUDE.md` 底座物理隔离，后续同步底座不会覆盖专属规则：

macOS / Linux：

```bash
mkdir -p ~/.claude/rules
cp new_device/claude/rules.md ~/.claude/rules/claude.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.claude/rules" | Out-Null
Copy-Item new_device/claude/rules.md "$HOME/.claude/rules/claude.md"
```

### 2. MCP 配置

按 [../../README.md#推荐工具清单](../../README.md#推荐工具清单) 选型后，通过 Claude Code 原生命令或配置文件自行添加与更新（如 `claude mcp add`）。
