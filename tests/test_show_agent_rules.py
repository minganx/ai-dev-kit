"""Agent 完整规则查看脚本单元测试。"""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.show_agent_rules import (
    SUPPORTED_AGENTS,
    collect_agent_layers,
    format_layers,
    main,
)


class ShowAgentRulesTest(unittest.TestCase):
    """验证仓库源视图、本机已落盘视图、项目层叠加与摘要输出。"""

    def test_repo_source_loads_base_and_tool_specific_rules(self) -> None:
        """验证仓库视图为四款 Agent 均加载通用底座与对应专属规则。"""
        for agent in SUPPORTED_AGENTS:
            layers = collect_agent_layers(agent, source="repo")
            self.assertEqual(len(layers), 2, msg=agent)
            self.assertEqual(layers[0].path.name, "AGENTS.md")
            self.assertIn(layers[1].path.name, ("rules.md", "rules.mdc"))

    def test_installed_source_reads_tool_paths_and_detects_legacy_gemini(self) -> None:
        """验证本机视图按各工具真实路径收集并暴露旧 GEMINI.md 叠加。"""
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / ".claude" / "rules").mkdir(parents=True)
            (home / ".claude" / "CLAUDE.md").write_text("# base\n", encoding="utf-8")
            (home / ".claude" / "rules" / "claude.md").write_text("# claude\n", encoding="utf-8")

            (home / ".codex").mkdir(parents=True)
            (home / ".codex" / "AGENTS.md").write_text("# codex\n", encoding="utf-8")
            (home / ".codex" / "AGENTS.override.md").write_text("# override\n", encoding="utf-8")

            (home / ".gemini" / "config" / "rules").mkdir(parents=True)
            (home / ".gemini" / "config" / "GEMINI.md").write_text("# legacy\n", encoding="utf-8")
            (home / ".gemini" / "config" / "AGENTS.md").write_text("# base\n", encoding="utf-8")
            (home / ".gemini" / "config" / "rules" / "antigravity.md").write_text("# agy\n", encoding="utf-8")

            claude_layers = collect_agent_layers("claude", source="installed", home=home)
            self.assertEqual([item.path.name for item in claude_layers], ["CLAUDE.md", "claude.md"])

            codex_layers = collect_agent_layers("codex", source="installed", home=home)
            self.assertEqual([item.path.name for item in codex_layers], ["AGENTS.override.md"])

            agy_layers = collect_agent_layers("antigravity", source="installed", home=home)
            self.assertEqual([item.path.name for item in agy_layers], ["GEMINI.md", "AGENTS.md", "antigravity.md"])

    def test_project_overlay_includes_agents_and_optional_skills(self) -> None:
        """验证指定项目目录时叠加项目规则与可选项目 Skill。"""
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "AGENTS.md").write_text("# project rules\n", encoding="utf-8")
            (project / "AGENTS.local.md").write_text("# local\n", encoding="utf-8")
            skill_dir = project / ".agents" / "skills" / "demo"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# demo skill\n", encoding="utf-8")

            without_skills = collect_agent_layers("claude", source="repo", project_dir=project)
            self.assertEqual([item.path.name for item in without_skills[-2:]], ["AGENTS.md", "AGENTS.local.md"])

            with_skills = collect_agent_layers(
                "claude", source="repo", project_dir=project, include_skills=True
            )
            self.assertEqual(with_skills[-1].path.name, "SKILL.md")

    def test_cli_summary_and_full_output(self) -> None:
        """验证命令行摘要模式不打印正文，完整模式包含规则正文。"""
        stdout_summary = io.StringIO()
        with patch("sys.stdout", stdout_summary):
            self.assertEqual(main(["claude", "antigravity", "--summary"]), 0)
        summary_text = stdout_summary.getvalue()
        self.assertIn("=== claude", summary_text)
        self.assertIn("=== antigravity", summary_text)
        self.assertNotIn("全局开发规则底座", summary_text)

        stdout_full = io.StringIO()
        with patch("sys.stdout", stdout_full):
            self.assertEqual(main(["codex"]), 0)
        full_text = stdout_full.getvalue()
        self.assertIn("全局开发规则底座", full_text)
        self.assertIn("Codex 专属规则", full_text)

    def test_format_layers_handles_empty_result(self) -> None:
        """验证无规则文件时给出明确提示。"""
        self.assertIn("未发现规则文件", format_layers("cursor", []))


if __name__ == "__main__":
    unittest.main()
