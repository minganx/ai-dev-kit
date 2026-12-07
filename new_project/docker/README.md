# Docker 可选套件

> 前置：先安装 **Docker**（含 Docker Engine / Docker Desktop）。

本目录仅提供跨项目稳定的 `.dockerignore`（不提供 `Dockerfile` 模板，基础镜像与多阶段构建因项目运行时差异极大，随项目维护即可）。

## 接入步骤

1. 将 `.dockerignore` 复制到项目根目录，并按项目实际目录裁剪。
2. 构建镜像前确认不会把 `.env`、`*.key`、`.git/`、`.venv/`、本地数据库或缓存打入构建上下文。
3. **保留 `README.md`**：Python `pyproject.toml` 通常声明 `readme = "README.md"`，切勿在 `.dockerignore` 中屏蔽 `README.md`，否则容器内执行 `uv sync` / `uv build` 会报错。
4. 若容器内使用 `uv` 需要国内 PyPI 镜像，容器不会自动读取宿主机 `~/.config/uv/uv.toml`，按需在构建参数或环境变量中传入 `UV_INDEX_URL`。
