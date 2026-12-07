# 新项目初始化

新建项目时，先复制「必装底座」，再按技术栈与协作需求挑选「可选模块」手工合入。

> 所有项目级能力（文档规范、Git Hook、Linter、Skill、Playwright、项目 MCP）都归属项目仓库自身，不依赖设备级全局配置。

## 0. 前置软件安装

| 级别 | 工具 | 说明 |
| --- | --- | --- |
| **必装** | **Git** | 版本控制与执行 Git Hooks |
| **必装** | **pre-commit** | 挂载并运行共享 Commit Hook（Python 项目使用 `uv` 时可直接通过 `uv run pre-commit` 运行，无需单独全局安装） |

各可选技术栈的额外前置（如 `Python 3.12+`、`uv`、`Node.js`）见对应子目录 `README.md`。

## 1. 必装 vs 可选总览

| 级别 | 模块 | 目录 / 文档 | 作用 |
| --- | --- | --- | --- |
| **必装** | 通用项目底座 | [required/](required/) | `AGENTS.md`、`CLAUDE.md`、`.gitattributes`、`.gitignore`、Commit Hook `.pre-commit-config.yaml` |
| **可选** | Python 工程套件 | [python/](python/README.md) | `Python 3.12+`、`uv`、Ruff（唯一规则源）、Pyright、Bandit、deptry、Commitizen |
| **可选** | Markdown 格式套件 | [markdown-prettier/](markdown-prettier/README.md) | Prettier 配置与忽略清单 |
| **可选** | Docker 忽略模板 | [docker/](docker/README.md) | `.dockerignore`（防密钥、`.git`、`.venv` 泄露进镜像） |
| **可选** | 项目级工程 Skill | [skills/](skills/README.md) | `docs-workflow`、`systematic-debug` |

## 2. 初始化步骤

1. **复制必装底座**：将 `required/` 中的文件复制到新项目根目录。
2. **补充项目事实**：编辑项目根目录 `AGENTS.md`，写入技术栈、目录、测试与构建命令、高风险禁区。
3. **固定 Commit Hook 版本**：将项目 `.pre-commit-config.yaml` 中的 `rev: <完整 Commit SHA>` 替换为本仓库最新已推送的完整 Commit SHA；若非 `uv` 托管的 Python 项目，直接执行（Python `uv` 项目先完成步骤 4 再用 `uv run pre-commit install`）：
   ```bash
   pre-commit install --hook-type pre-commit --hook-type commit-msg
   ```
4. **按需合入可选模块**：
   - Python 项目：按 [python/README.md](python/README.md) 复制配置并执行 `uv add --dev ...`；
   - 需要统一 Markdown 排版：按 [markdown-prettier/README.md](markdown-prettier/README.md) 接入 Prettier；
   - 需要容器化构建：按 [docker/README.md](docker/README.md) 复制 `.dockerignore`；
   - 需要项目工作流 Skill：从 [skills/](skills/README.md) 挑需要的目录复制到项目 `.agents/skills/`。
5. **跑通全部检查后提交**：确认替换完所有 `replace-me` / `replace_me` / 占位符，并执行项目质量检查通过。

## 3. 项目专属能力与自治边界

- **项目级 MCP 与浏览器验证**：Playwright / Chrome DevTools MCP、数据库（Postgres / SQLite）、Sentry、Linear 等仅在需要的项目内声明（选型入口见 [../README.md#推荐工具清单](../README.md#推荐工具清单)），凭据只留本机环境变量或被 `.gitignore` 忽略的文件。
- **领域专属 Review 清单**：主流 AI 工具均已内置通用代码审查；仅当项目存在高风险领域红线（账务幂等、迁移禁锁表、合规脱敏等）时，在 `.agents/skills/` 维护面向该领域的短清单。
- **非代码工作区（如 Obsidian 知识库）**：同样视作独立项目自治——根目录 `AGENTS.md` 维护该库结构与写作规范（Claude 用 3 行 `CLAUDE.md` 导入），专属工作流放入库内 `.agents/skills/`；若需在代码仓跨目录写笔记，仅在设备本机留极薄路由指向知识库 `AGENTS.md`。
