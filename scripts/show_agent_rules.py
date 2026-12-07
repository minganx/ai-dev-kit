#!/usr/bin/env python3
"""只读汇总并展示指定 Agent 的完整生效规则（底座 + 工具专属 + 可选项目层）。"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SUPPORTED_AGENTS = ("claude", "codex", "cursor", "antigravity")


@dataclass(frozen=True)
class RuleLayer:
    """表示单个已发现的规则或 Skill 层级文件。

    Attributes:
        layer: 层级标签（如「全局底座」「工具专属」「项目规则」）。
        path: 源文件绝对路径。
        content: 文件 UTF-8 文本内容。
    """

    layer: str
    path: Path
    content: str

    @property
    def byte_size(self) -> int:
        """返回内容的 UTF-8 字节长度。"""
        return len(self.content.encode("utf-8"))

    @property
    def line_count(self) -> int:
        """返回内容的行数。"""
        return len(self.content.splitlines())


def _read_layer(layer: str, path: Path) -> RuleLayer | None:
    """读取单个文件为 RuleLayer；文件不存在时返回 None。

    Args:
        layer: 层级显示名称。
        path: 目标文件路径。

    Returns:
        文件存在时返回对应 RuleLayer，否则返回 None。
    """
    if not path.is_file():
        return None
    return RuleLayer(layer=layer, path=path, content=path.read_text(encoding="utf-8"))


def _collect_repo_layers(agent: str, repo_root: Path) -> list[RuleLayer]:
    """按仓库源文件收集指定 Agent 的全局规则层。

    Args:
        agent: 目标 Agent 名称。
        repo_root: `ai-dev-kit` 仓库根目录。

    Returns:
        按生效顺序排列的 RuleLayer 列表。
    """
    layers: list[RuleLayer] = []
    base = _read_layer("全局底座（仓库源）", repo_root / "new_device" / "shared" / "AGENTS.md")
    if base is not None:
        layers.append(base)

    extra_candidates = {
        "claude": repo_root / "new_device" / "claude" / "rules.md",
        "codex": repo_root / "new_device" / "codex" / "rules.md",
        "cursor": repo_root / "new_device" / "cursor" / "rules.mdc",
        "antigravity": repo_root / "new_device" / "antigravity" / "rules.md",
    }
    extra = _read_layer(f"{agent} 专属规则（仓库源）", extra_candidates[agent])
    if extra is not None:
        layers.append(extra)
    return layers


def _collect_installed_layers(agent: str, home: Path) -> list[RuleLayer]:
    """按本机真实落盘路径收集指定 Agent 的全局规则层。

    Args:
        agent: 目标 Agent 名称。
        home: 用户主目录路径。

    Returns:
        按实际加载顺序排列的 RuleLayer 列表。
    """
    layers: list[RuleLayer] = []
    if agent == "claude":
        for label, path in (("全局底座", home / ".claude" / "CLAUDE.md"),):
            item = _read_layer(label, path)
            if item is not None:
                layers.append(item)
        rules_dir = home / ".claude" / "rules"
        if rules_dir.is_dir():
            for md in sorted(rules_dir.glob("*.md")):
                item = _read_layer("Claude 规则目录", md)
                if item is not None:
                    layers.append(item)
    elif agent == "codex":
        override = _read_layer("Codex 全局覆盖（覆盖 AGENTS.md）", home / ".codex" / "AGENTS.override.md")
        if override is not None:
            layers.append(override)
        else:
            item = _read_layer("Codex 全局规则（单文件）", home / ".codex" / "AGENTS.md")
            if item is not None:
                layers.append(item)
    elif agent == "cursor":
        rules_dir = home / ".cursor" / "rules"
        if rules_dir.is_dir():
            for mdc in sorted(rules_dir.glob("*.mdc")):
                item = _read_layer("Cursor 全局规则", mdc)
                if item is not None:
                    layers.append(item)
    elif agent == "antigravity":
        for label, path in (
            ("旧版全局规则（需防叠加）", home / ".gemini" / "GEMINI.md"),
            ("旧版 config/GEMINI.md（需防叠加）", home / ".gemini" / "config" / "GEMINI.md"),
            ("全局底座", home / ".gemini" / "config" / "AGENTS.md"),
        ):
            item = _read_layer(label, path)
            if item is not None:
                layers.append(item)
        rules_dir = home / ".gemini" / "config" / "rules"
        if rules_dir.is_dir():
            for md in sorted(rules_dir.glob("*.md")):
                item = _read_layer("Antigravity 规则目录", md)
                if item is not None:
                    layers.append(item)
    return layers


def _collect_project_layers(project_dir: Path, *, include_skills: bool) -> list[RuleLayer]:
    """收集目标项目目录下的项目规则与可选项目 Skill。

    Args:
        project_dir: 目标项目根目录。
        include_skills: 是否展开 `.agents/skills/*/SKILL.md` 正文。

    Returns:
        项目层 RuleLayer 列表。
    """
    layers: list[RuleLayer] = []
    for label, name in (
        ("项目规则", "AGENTS.md"),
        ("项目本机私有规则", "AGENTS.local.md"),
    ):
        item = _read_layer(label, project_dir / name)
        if item is not None:
            layers.append(item)

    if include_skills:
        skills_dir = project_dir / ".agents" / "skills"
        if skills_dir.is_dir():
            for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
                item = _read_layer(f"项目 Skill ({skill_md.parent.name})", skill_md)
                if item is not None:
                    layers.append(item)
    return layers


def collect_agent_layers(
    agent: str,
    *,
    source: str = "repo",
    repo_root: Path = REPO_ROOT,
    home: Path | None = None,
    project_dir: Path | None = None,
    include_skills: bool = False,
) -> list[RuleLayer]:
    """汇总指定 Agent 在给定来源与可选项目下的全部规则层。

    Args:
        agent: 目标 Agent 名称，须位于 `SUPPORTED_AGENTS`。
        source: 来源模式，`"repo"` 读取仓库源文件，`"installed"` 读取本机落盘文件。
        repo_root: `ai-dev-kit` 仓库根目录。
        home: `source="installed"` 时使用的用户主目录，默认当前用户 HOME。
        project_dir: 可选项目根目录，用于叠加查看项目层规则。
        include_skills: 指定 `project_dir` 时是否一并展开项目 `.agents/skills/*/SKILL.md`。

    Returns:
        按“全局底座 → 工具专属 → 项目规则（→ 项目 Skill）”顺序排列的 RuleLayer 列表。

    Raises:
        ValueError: `agent` 或 `source` 不合法时抛出。
    """
    if agent not in SUPPORTED_AGENTS:
        raise ValueError(f"不支持的 Agent：{agent}")
    if source not in ("repo", "installed"):
        raise ValueError(f"不支持的来源模式：{source}")

    resolved_home = (home or Path.home()).expanduser().resolve()
    if source == "repo":
        layers = _collect_repo_layers(agent, repo_root.resolve())
    else:
        layers = _collect_installed_layers(agent, resolved_home)

    if project_dir is not None:
        layers.extend(
            _collect_project_layers(project_dir.expanduser().resolve(), include_skills=include_skills)
        )
    return layers


def format_layers(agent: str, layers: Sequence[RuleLayer], *, summary_only: bool = False) -> str:
    """将收集到的规则层格式化为可读文本或对比摘要。

    Args:
        agent: 目标 Agent 名称。
        layers: 该 Agent 的规则层列表。
        summary_only: 为 True 时仅输出文件清单、行数与字节统计，不输出正文。

    Returns:
        可直接打印到终端的格式化字符串。
    """
    total_bytes = sum(item.byte_size for item in layers)
    total_lines = sum(item.line_count for item in layers)
    header = f"=== {agent}（共 {len(layers)} 个文件，{total_lines} 行，{total_bytes} B）==="
    if not layers:
        return f"{header}\n（未发现规则文件）\n"

    lines = [header]
    for index, item in enumerate(layers, 1):
        lines.append(f"[{index}] {item.layer} | {item.path} ({item.line_count} 行, {item.byte_size} B)")
    if summary_only:
        return "\n".join(lines) + "\n"

    for index, item in enumerate(layers, 1):
        lines.append("")
        lines.append(f"--- [{index}] {item.layer}: {item.path} ---")
        lines.append(item.content.rstrip("\n"))
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。

    Returns:
        配置完成的 `ArgumentParser` 实例。
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "agents",
        nargs="*",
        choices=SUPPORTED_AGENTS,
        help="要查看的 Agent（可多选，省略或使用 --all 时查看全部四家）",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="查看全部四款 Agent",
    )
    parser.add_argument(
        "--source",
        choices=("repo", "installed"),
        default="repo",
        help="repo=读取本仓库源文件（默认）；installed=读取本机已落盘文件",
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=None,
        help="配合 --source installed 指定用户主目录（如 WSL 下传 /mnt/c/Users/<用户名> 查看 Windows）",
    )
    parser.add_argument(
        "--project",
        type=Path,
        default=None,
        help="叠加指定项目根目录的 AGENTS.md（及 AGENTS.local.md）",
    )
    parser.add_argument(
        "--include-skills",
        action="store_true",
        help="配合 --project 一并展开项目 .agents/skills/*/SKILL.md 正文",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="仅输出各层级文件清单、行数与字节统计，便于快速对比差异",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """命令行入口：打印指定 Agent 的完整生效规则或统计摘要。

    Args:
        argv: 可选命令行参数列表；为 None 时读取 `sys.argv[1:]`。

    Returns:
        进程退出码（正常返回 0）。
    """
    args = build_parser().parse_args(argv)
    target_agents = SUPPORTED_AGENTS if (args.all or not args.agents) else tuple(dict.fromkeys(args.agents))
    blocks = [
        format_layers(
            agent,
            collect_agent_layers(
                agent,
                source=args.source,
                home=args.home,
                project_dir=args.project,
                include_skills=args.include_skills,
            ),
            summary_only=args.summary,
        )
        for agent in target_agents
    ]
    sys.stdout.write("\n".join(blocks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
