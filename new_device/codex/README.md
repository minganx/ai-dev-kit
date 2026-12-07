# Codex 新设备初始化

> 前置：先完成 Codex CLI 本体安装与登录认证。

## 目标路径

| 级别 | 作用 | 目标路径 |
| --- | --- | --- |
| **必装** | 全局规则（单文件：底座 + 可选专属规则拼接） | `~/.codex/AGENTS.md` |
| **可选** | 全局 MCP | 由 `codex mcp` 原生管理（`~/.codex/config.toml`） |

## 必装步骤

### 写入全局规则

Codex 全局规则为单文件（`AGENTS.override.md` 是整文件替换而非追加），总大小上限默认 32 KiB。

**推荐：底座 + [rules.md](rules.md)（Codex 专属规则）拼接写入**

macOS / Linux：

```bash
mkdir -p ~/.codex
{
  cat new_device/shared/AGENTS.md
  printf '\n'
  cat new_device/codex/rules.md
} > ~/.codex/AGENTS.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME/.codex" | Out-Null
$base = Get-Content -Raw -Encoding UTF8 new_device/shared/AGENTS.md
$extra = Get-Content -Raw -Encoding UTF8 new_device/codex/rules.md
[System.IO.File]::WriteAllText("$HOME/.codex/AGENTS.md", $base + "`n" + $extra, [System.Text.UTF8Encoding]::new($false))
```

如不需要 Codex 专属规则，只复制 `new_device/shared/AGENTS.md` 到 `~/.codex/AGENTS.md` 即可。

## 可选步骤

### MCP 配置

按 [../../README.md#推荐工具清单](../../README.md#推荐工具清单) 选型后，使用 Codex 原生 CLI（`codex mcp add` / `codex mcp list`）自行管理。
