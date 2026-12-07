# 项目级工程 Skill 模板（可选）

所有 Skill 均按项目需要复制到目标项目的 `.agents/skills/<skill-name>/`，随项目仓库一起演进和裁剪，不安装到设备全局目录。

> Cursor、Codex、Antigravity 原生发现项目 `.agents/skills/*/SKILL.md`；如项目同时使用 Claude Code，可在支持软链的环境将 `.claude/skills/<name>` 指向 `../.agents/skills/<name>`，或对话时显式 `@.agents/skills/<name>/SKILL.md` 引用，避免维护两份正文副本。

## 可选清单

| Skill | 适用场景 |
| --- | --- |
| [docs-workflow](docs-workflow/SKILL.md) | 中大型软件工程项目的阶段方案、能力沉淀（`docs/ability/`）、双视角架构图与过期文档清理 |
| [systematic-debug](systematic-debug/SKILL.md) | 复杂故障、偶发 Bug、回归问题的根因定位与验证闭环 |

## 复制示例

```bash
mkdir -p <项目路径>/.agents/skills
cp -r new_project/skills/docs-workflow <项目路径>/.agents/skills/
```

复制后可直接按当前项目目录、命令和业务约束裁剪正文。
