# Antigravity 新设备初始化

> 前置：先完成 Antigravity CLI（`agy`）、IDE 或 Antigravity 2.0 本体安装与登录认证。三者共用 `~/.gemini/config/`。

## 目标路径

| 级别 | 作用 | 目标路径 |
| --- | --- | --- |
| **必装** | 通用规则底座 | `~/.gemini/config/AGENTS.md`（无需 frontmatter，单文件上限 24 KB） |
| **可选** | Antigravity 专属规则（独立文件，不被底座覆盖） | `~/.gemini/config/rules/antigravity.md` |
| **可选** | 全局 MCP | `~/.gemini/config/mcp_config.json`（或 `agy mcp` 原生管理） |

## 必装步骤

### 1. 写入通用规则底座

macOS / Linux：

```bash
mkdir -p ~/.gemini/config
cp new_device/shared/AGENTS.md ~/.gemini/config/AGENTS.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.gemini/config" | Out-Null
Copy-Item new_device/shared/AGENTS.md "$HOME/.gemini/config/AGENTS.md"
```

### 2. 检查避免与旧 `GEMINI.md` 重复叠加（重要）

Antigravity 的全局规则采用**累加合并（cumulative）**机制，会同时加载 `~/.gemini/GEMINI.md`、`~/.gemini/config/GEMINI.md`、`~/.gemini/config/AGENTS.md` 与 `~/.gemini/config/rules/*.md`。

- 写入 `~/.gemini/config/AGENTS.md` 后，检查本机是否存在旧的 `~/.gemini/GEMINI.md` 或 `~/.gemini/config/GEMINI.md`；
- 如存在旧规则，将其中仍需保留的 Antigravity 专属项迁移到独立文件 `~/.gemini/config/rules/antigravity.md`，然后删除或清空旧 `GEMINI.md`，避免双份规则同时注入并消耗常驻规则预算（总计 20,000 tokens）。

## 可选步骤

### 1. 写入 Antigravity 专属规则

Antigravity 原生累加加载 `~/.gemini/config/rules/*.md`（带 `trigger: always_on` 头），与 `~/.gemini/config/AGENTS.md` 底座物理隔离：

macOS / Linux：

```bash
mkdir -p ~/.gemini/config/rules
cp new_device/antigravity/rules.md ~/.gemini/config/rules/antigravity.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.gemini/config/rules" | Out-Null
Copy-Item new_device/antigravity/rules.md "$HOME/.gemini/config/rules/antigravity.md"
```

### 2. MCP 配置

按 [../../README.md#推荐工具清单](../../README.md#推荐工具清单) 选型后，使用 `agy mcp add` / `agy mcp list` 或直接编辑 `~/.gemini/config/mcp_config.json` 维护。远程 MCP 仅支持 Streamable HTTP（直接写 `{"url": "..."}`，不支持旧版 SSE）。
