# AI Dev Kit 仓库维护规则

本仓库维护跨设备、跨项目复用的稳定 AI 开发治理资产与共享 Commit Hook，不引入跨工具自动化安装器。

## 仓库结构

- `new_device/`：新设备初始化指南（按工具分目录）与单一源文件 `shared/`。
- `new_project/`：新项目初始化模板（`required/` 必装底座 + `python/`、`markdown-prettier/`、`docker/`、`skills/` 等可选模块）。
- `hooks/`：可被 `pre-commit` 直接引用的纯标准库 Python Git Hook。
- `scripts/`：纯标准库只读辅助脚本（如 `show_agent_rules.py`），不承担跨工具写入或安装状态机职责。
- `tests/`：Hook 与辅助脚本的单元测试。

## 维护约束

- `new_device/shared/AGENTS.md` 是跨工具通用底座的唯一源文件，保持 ~30–35 行稳定底线；工具/模型专属差异规则归属各自目录 `new_device/<工具>/`，不在底座中混写，也不在各工具目录复制底座正文。
- 所有 Skill 归属项目级模板（`new_project/skills/`），不在 `new_device/` 引入全局 Skill 同步；个人知识库与非工程写作规范（如 Obsidian）不迁入本仓。
- Ruff 规则只在 `new_project/python/pyproject.toml` 维护唯一一份；`uv` 镜像只放在 `new_device/shared/uv/uv.toml`，不写进项目模板。
- 模板中不硬编码开发工具次版本号、特定业务项目目录或已退役工具路径。
- 不维护第三方 MCP/插件的自动同步代码，不在 Hook 中硬编码 AI 署名黑名单（统一使用白名单放行策略）。
- `hooks/` 兼容 Python 3.9+ 且仅使用标准库，只做可机械判断的规范化与校验，不判断业务语义。
- 所有 Python 代码统一使用 **Google Style docstring**（参数与返回值说明按 `Args:` / `Returns:` 组织，不重复函数签名中的类型注解）。
- 不提交 Token、API Key、凭据、会话记录或公司邮箱。

## 验证与提交

- 修改代码后必须执行 `python3 -m unittest discover -s tests`（Windows：`py -3 -m unittest discover -s tests`）。
- 交付前执行 `git diff --check`。
- Commit 使用 Conventional Commits（`type: 描述` 或 `type: (scope) 描述`），附带说明问题、原因、修改和结果的有效正文；执行 `git commit` 前先向用户确认提交内容，禁止 `--no-verify`。
