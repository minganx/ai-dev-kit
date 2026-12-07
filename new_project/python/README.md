# Python 项目可选套件

> 前置：先安装 **Python 3.12+** 与 **uv**（官方文档见 [../../README.md#推荐工具清单](../../README.md#推荐工具清单)）。

本套件为 Python 项目提供 Ruff（唯一规则源，含 Google Style docstring 强检）、Pyright、Bandit、deptry、Commitizen 与 `pre-commit` 模板，不在模板中硬编码开发工具次版本号或 PyPI 镜像源。

## 接入步骤

1. 将本目录下的 `pyproject.toml`、`pyrightconfig.json` 复制到项目根目录。
2. 按项目实际情况修改占位项：
   - `pyproject.toml` 中的 `replace-me`、`replace_me`、`requires-python`、`target-version` 与源码目录（默认 `src` 布局）；
   - `pyrightconfig.json` 中的 `pythonVersion`、`include`、`extraPaths`（如不使用 `.venv` 虚拟环境，同步调整 `venvPath`/`venv`）。
3. 使用 `uv` 安装当前最新开发工具（自动写入锁文件 `uv.lock`，按需删减不需要的工具）：
   ```bash
   uv add --dev pytest ruff pyright bandit deptry pre-commit commitizen
   ```
   > 若使用国内镜像，在设备级 `~/.config/uv/uv.toml` 配置（见 `new_device/shared/uv/uv.toml`），不要写进项目 `pyproject.toml`。
4. 将 `pre-commit-python.yaml` 中的 Hook 片段按需合并到项目根目录的 `.pre-commit-config.yaml`，并安装 Git Hooks：
   ```bash
   uv run pre-commit install --hook-type pre-commit --hook-type commit-msg
   ```
5. 验证整套检查通过：
   ```bash
   uv run pre-commit run --all-files
   ```

## 版本发布与 CHANGELOG（Commitizen）

- 自动按提交类型升级版本号、打 Tag 并增量追加 `CHANGELOG.md`：
  ```bash
  uv run cz bump --changelog
  ```
- 增量模式不会覆盖已有的历史版本内容，可在发版后按需在顶部版本段手工补充 2–3 行“版本更新说明 / 升级注意事项”。
- 若历史版本较长希望自动折叠，可在 `[tool.commitizen]` 配置 `changelog_template` 指定 Jinja2 模板并用 `<details><summary>` 包裹历史区块。
