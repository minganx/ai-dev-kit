# Markdown Prettier 可选套件

> 前置：先安装 **Node.js**（含 `npm` / `npx`）。

不在模板中硬编码 Prettier 版本，初始化时由项目本地 `npm` 安装并锁定版本。

## 接入步骤

1. 将 `.prettierrc.json` 与 `.prettierignore` 复制到项目根目录。
2. 在项目根目录安装精确版本 Prettier（如尚无 `package.json`，先执行 `npm init -y`）：
   ```bash
   npm install --save-dev --save-exact prettier
   ```
3. 在项目 `package.json` 的 `scripts` 中添加：
   ```json
   {
     "scripts": {
       "check:markdown": "prettier --check \"**/*.md\"",
       "format:markdown": "prettier --write \"**/*.md\""
     }
   }
   ```
4. 如需在提交前自动格式化 Markdown，将以下 Hook 合并到项目 `.pre-commit-config.yaml` 的 `repo: local` 下：
   ```yaml
   - id: prettier-markdown
     name: Prettier Markdown
     entry: npx --no-install prettier --write
     language: system
     types: [markdown]
     files: \.md$
   ```
5. 提交 `package.json`、锁文件与 Prettier 配置，不提交 `node_modules/`。IDE 设置建议启用 `prettier.requireConfig: true`。
