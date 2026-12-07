# Cursor 新设备初始化

> 前置：先完成 Cursor IDE（及可选 Cursor CLI）本体安装与登录。

## 目标路径

| 级别 | 作用 | 目标路径 |
| --- | --- | --- |
| **必装** | 通用规则底座 | `~/.cursor/rules/agents.mdc`（带 `alwaysApply: true` 头） |
| **必装** | 关闭 Commit/PR Attribution | Cursor IDE 设置 + `~/.cursor/cli-config.json`（如用 CLI） |
| **可选** | Cursor 专属规则（独立文件，不被底座覆盖） | `~/.cursor/rules/cursor.mdc` |
| **可选** | 全局 MCP | `~/.cursor/mcp.json`（或在 Cursor Settings -> MCP 配置） |

## 必装步骤

### 1. 生成通用规则底座

Cursor 的全局 `.mdc` 规则需要 YAML frontmatter 头部：

macOS / Linux：

```bash
mkdir -p ~/.cursor/rules
{
  printf '%s\n' '---' 'description: 全局开发规则底座' 'alwaysApply: true' '---' ''
  cat new_device/shared/AGENTS.md
} > ~/.cursor/rules/agents.mdc
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.cursor/rules" | Out-Null
$header = "---`ndescription: 全局开发规则底座`nalwaysApply: true`n---`n`n"
$body = Get-Content -Raw -Encoding UTF8 new_device/shared/AGENTS.md
[System.IO.File]::WriteAllText("$HOME/.cursor/rules/agents.mdc", $header + $body, [System.Text.UTF8Encoding]::new($false))
```

### 2. 关闭 `Co-authored-by: Cursor <cursoragent@cursor.com>`

- **IDE**：打开 `Settings -> Agents`（或 `Git & Pull Requests`）`-> Attribution`，关闭 **Commit Attribution** 和 **PR Attribution**。
- **Cursor CLI**（如有使用）：在 `~/.cursor/cli-config.json` 合并：

```json
{
  "attribution": {
    "attributeCommitsToAgent": false
  }
}
```

> Cursor 部分 CLI / Cloud Agent 场景可能绕过开关，项目内启用本仓库的 `check-commit-message` Hook 可做最终兜底自动剥离。

## 可选步骤

### 1. 写入 Cursor 专属规则

Cursor 原生支持 `~/.cursor/rules/` 下多个 `.mdc` 文件，与 `agents.mdc` 底座物理隔离，更新底座不会覆盖专属规则：

macOS / Linux：

```bash
mkdir -p ~/.cursor/rules
cp new_device/cursor/rules.mdc ~/.cursor/rules/cursor.mdc
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.cursor/rules" | Out-Null
Copy-Item new_device/cursor/rules.mdc "$HOME/.cursor/rules/cursor.mdc"
```

### 2. MCP 配置

按 [../../README.md#推荐工具清单](../../README.md#推荐工具清单) 选型后，在 Cursor 设置界面或 `~/.cursor/mcp.json` 中原生维护。
