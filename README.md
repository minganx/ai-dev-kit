# AI Dev Kit

个人跨设备、跨项目的 AI 开发治理套件，支持 Claude Code、Codex、Cursor、Antigravity，兼容 macOS、Linux、Windows。

## 预期目标与边界

- **目标**：沉淀**低变化率、跨项目复用、抗腐化**的 AI 工程治理资产，让新设备上手与新项目落地都有清晰一致的基线。
- **非目标（不纳入本仓）**：
  - 不维护跨工具自动化安装器或 MCP 协议同步脚本；
  - 不硬编码开发工具次版本号、特定业务目录或第三方 AI 工具黑名单；
  - 不把特定模型/工具的差异指令塞进通用底座（工具专属规则按目录隔离在 `new_device/<工具>/`）；
  - 不收录个人知识库或非工程写作规范（如 Obsidian 笔记库视作独立项目自治）。

## 设计原则

- **零被动维护税**：不绑定外部工具易变的 CLI 语法或私有协议，只对接稳定原生文件路径与白名单机制。
- **场景导向 + 单一源文件**：按「新设备初始化」「新项目初始化」两个场景查阅，场景内明确区分**必装**与**可选**；共享正文只在唯一源文件维护。
- **项目的能力项目管**：所有 Skill、Ruff 规则、Playwright 与项目级 MCP 均归属项目仓库自身，不污染设备全局环境。
- **机械护栏兜底**：可机械执行的 Commit 规范落在独立 Python 标准库 Hook 中，不依赖单一 AI 工具私有能力。

## 使用入口

| 场景 | 入口 | 内容 |
| --- | --- | --- |
| **新设备初始化** | [new_device/README.md](new_device/README.md) | 通用规则底座、各工具专属规则、Git 全局忽略、`uv` 镜像、关闭 Attribution 指南 |
| **新项目初始化** | [new_project/README.md](new_project/README.md) | 通用项目底座（`AGENTS.md` / Git / pre-commit Hook）、Python / Markdown / Docker 可选模板、项目级工程 Skill 模板 |
| **共享 Commit Hook** | [hooks/check_commit_message.py](hooks/check_commit_message.py) | 按白名单剥离 `Co-authored-by`、自动改写 `type(scope):` 为 `type: (scope)`、校验正文非空且无占位符 |
| **规则全景查阅** | [scripts/show_agent_rules.py](scripts/show_agent_rules.py) | 只读拼接展示指定 Agent 的完整生效指令（底座 + 工具专属 + 可选项目层），支持仓库源与本机已落盘对比 |

## 推荐工具清单

本仓库不自动安装或同步第三方工具；以下清单仅提供选型边界与官方文档入口，按需查阅官方文档完成安装与升级。

### CLI（优先于同类 MCP，零上下文税）

| 工具 | 用途 | 官方文档 |
| --- | --- | --- |
| **Git** | 版本控制（不装 Git MCP） | https://git-scm.com/docs |
| **GitHub CLI (`gh`)** | PR / Issue / Actions 操作（直接替代 GitHub MCP） | https://cli.github.com/manual/ |
| **uv** | Python 包管理、虚拟环境与脚本运行 | https://docs.astral.sh/uv/ |
| **Ruff** | Python Linter 与 Formatter（项目级随 `uv` 安装） | https://docs.astral.sh/ruff/ |
| **ripgrep (`rg`)** | 高速代码全文检索 | https://github.com/BurntSushi/ripgrep |
| **fd** | 高速文件查找 | https://github.com/sharkdp/fd |
| **pre-commit** | Git Hook 统一管理 | https://pre-commit.com/ |

### MCP（严控全局常驻 ≤ 2–3 个，各工具原生管理）

| 工具 | 适用场景 | 建议层级 | 官方文档 |
| --- | --- | --- | --- |
| **Context7** | 查询框架/SDK 精确版本文档与 API，降低过时幻觉 | 全局常驻（各工具单独配 Key） | https://context7.com/docs/resources/all-clients |
| **DeepWiki** | 免鉴权查询公开 GitHub 仓库架构与源码（Streamable HTTP：`https://mcp.deepwiki.com/mcp`） | 全局常驻（轻量） | https://deepwiki.com |
| **Playwright MCP** | Web 前端、UI 渲染与 E2E 验证（Antigravity 自带浏览器，主要补给其他工具） | 项目级 / 按需启用 | https://github.com/microsoft/playwright-mcp |
| **Chrome DevTools MCP** | Chrome DOM / Console / Network / 性能调试 | 项目级 / 按需启用 | https://github.com/ChromeDevTools/chrome-devtools-mcp |

> **不建议装的 MCP**：Git / GitHub MCP（用 `git` / `gh` CLI）、Sequential Thinking（现代模型已内置推理）、Filesystem / Shell / Fetch（各 Agent 均已内置）、全局重型 CodeGraph（大仓优先 IDE/LSP 或项目级按需索引）。

### 第三方 Skill 生态（按项目按需引入，由上游管理版本）

| 资源 | 说明 | 官方文档 |
| --- | --- | --- |
| **Agent Skills 规范** | 跨工具 `SKILL.md` 开放标准 | https://agentskills.io |
| **Skills 目录与 CLI (`npx skills`)** | 开放 Skill 索引与跨工具安装器 | https://skills.sh/ （仓库：https://github.com/vercel-labs/skills ） |
| **Anthropic 官方 Skills** | 官方维护的高质量 Skill 参考实现 | https://github.com/anthropics/skills |
| **Archify** | 生成交互式架构、时序与数据流图（按需安装） | https://github.com/tt-a1i/archify |

## 验证

```bash
python3 -m unittest discover -s tests
```

Windows：

```powershell
py -3 -m unittest discover -s tests
```
