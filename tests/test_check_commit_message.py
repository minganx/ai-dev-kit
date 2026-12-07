"""Commit message Hook 单元测试。"""

from __future__ import annotations

import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hooks.check_commit_message import main, normalize_message, validate_message


class CheckCommitMessageTest(unittest.TestCase):
    """覆盖 Commit message 规范化、白名单署名清理与校验逻辑。"""

    def test_rewrites_scope_into_description_and_preserves_breaking_mark(self) -> None:
        """验证标题中的 scope 被移至冒号后并保留破坏性变更标记。"""
        self.assertEqual(
            normalize_message("feat(auth): 增加令牌续期\n\n补充续期逻辑。\n"),
            "feat: (auth) 增加令牌续期\n\n补充续期逻辑。\n",
        )
        self.assertEqual(
            normalize_message("fix(api/v2)!: 调整错误响应结构\n\n说明迁移影响。\n"),
            "fix!: (api/v2) 调整错误响应结构\n\n说明迁移影响。\n",
        )

    def test_leaves_non_scope_merge_and_revert_subjects_untouched(self) -> None:
        """验证无 scope 标题及 Merge/Revert 自动提交标题保持原样。"""
        for subject in (
            "feat: (auth) 已经是目标格式",
            "docs: 补充初始化说明",
            "Merge branch 'main' into feat/hooks",
            'Revert "feat(auth): 增加令牌续期"',
        ):
            original = f"{subject}\n\n说明背景与结果。\n"
            self.assertEqual(normalize_message(original), original)

    def test_strips_all_coauthors_by_default_and_preserves_comments(self) -> None:
        """验证默认剥离全部 Co-authored-by 行并保留 Git 注释行。"""
        raw = (
            "feat(hooks): 支持白名单清理署名\n"
            "\n"
            "改为默认剥离未放行的 Co-authored-by 行。\n"
            "\n"
            "Co-authored-by: Cursor <cursoragent@cursor.com>\n"
            "Co-Authored-By: Unknown Bot <bot@new-agent.dev>\n"
            "Co-authored-by: Alice <alice@example.com>\n"
            "# Please enter the commit message for your changes.\n"
        )
        expected = (
            "feat: (hooks) 支持白名单清理署名\n"
            "\n"
            "改为默认剥离未放行的 Co-authored-by 行。\n"
            "# Please enter the commit message for your changes.\n"
        )
        self.assertEqual(normalize_message(raw), expected)

    def test_allows_whitelisted_coauthor_domains_and_emails_only(self) -> None:
        """验证仅放行精确命中白名单域名或邮箱的署名，拒绝仿冒后缀域名。"""
        raw = (
            "feat: 协作提交\n"
            "\n"
            "说明本次协作改动。\n"
            "\n"
            "Co-authored-by: Colleague <dev@company.com>\n"
            "Co-authored-by: Partner <partner@partner.org>\n"
            "Co-authored-by: Spoof <dev@evilcompany.com>\n"
            "Co-authored-by: Cursor <cursoragent@cursor.com>\n"
            "Co-authored-by: NoEmailBot\n"
        )
        expected = (
            "feat: 协作提交\n"
            "\n"
            "说明本次协作改动。\n"
            "\n"
            "Co-authored-by: Colleague <dev@company.com>\n"
            "Co-authored-by: Partner <partner@partner.org>\n"
        )
        actual = normalize_message(
            raw,
            allowed_coauthor_domains=("@company.com",),
            allowed_coauthor_emails=("PARTNER@partner.org",),
        )
        self.assertEqual(actual, expected)

    def test_validate_message_skips_git_generated_special_subjects(self) -> None:
        """验证 Git 自动生成的特殊提交标题跳过正文校验。"""
        for subject in (
            "Merge branch 'main' into feat/x",
            'Revert "feat: 增加导出"',
            "fixup! feat: 增加导出",
            "squash! fix: 修复超时",
            "amend! docs: 补充说明",
            "bump: version 0.1.0 → 0.2.0",
        ):
            self.assertEqual(validate_message(f"{subject}\n"), [])

    def test_validate_message_requires_non_empty_body_without_length_limit(self) -> None:
        """验证正文仅要求非空且无占位符，不限制最短字数。"""
        self.assertEqual(validate_message(""), ["缺少 Commit subject。"])
        self.assertEqual(validate_message("fix: 标题"), ["Commit 必须包含正文。"])
        self.assertEqual(validate_message("fix: 标题\n\n修错别字。"), [])
        self.assertTrue(
            any("占位符" in err for err in validate_message("fix: 标题\n\n原因待补充"))
        )
        self.assertTrue(
            any("占位符" in err for err in validate_message("fix: 标题\n\nTODO 补充说明"))
        )

    def test_whitelisted_coauthor_does_not_trigger_placeholder_or_replace_body(self) -> None:
        """验证保留的署名邮箱尖括号不误报占位符，也不能替代有效正文。"""
        valid = "feat: 协作改动\n\n更新配置。\n\nCo-authored-by: Alice <alice@company.com>\n"
        self.assertEqual(validate_message(valid), [])

        trailer_only = "feat: 协作改动\n\nCo-authored-by: Alice <alice@company.com>\n"
        self.assertEqual(validate_message(trailer_only), ["Commit 必须包含正文。"])

    def test_cli_applies_whitelist_and_disable_flags(self) -> None:
        """验证命令行入口支持白名单放行与关闭开关。"""
        with tempfile.TemporaryDirectory() as directory:
            msg_file = Path(directory) / "COMMIT_EDITMSG"
            raw = (
                "feat(cli): 支持白名单参数\n\n"
                "补充白名单放行逻辑。\n\n"
                "Co-authored-by: Team <me@company.com>\n"
                "Co-authored-by: Cursor <cursoragent@cursor.com>\n"
            )
            msg_file.write_text(raw, encoding="utf-8")
            self.assertEqual(
                main(["--allow-coauthor-domain", "company.com", str(msg_file)]),
                0,
            )
            self.assertEqual(
                msg_file.read_text(encoding="utf-8"),
                "feat: (cli) 支持白名单参数\n\n"
                "补充白名单放行逻辑。\n\n"
                "Co-authored-by: Team <me@company.com>\n",
            )

            msg_file.write_text(raw, encoding="utf-8")
            self.assertEqual(
                main(["--keep-coauthors", "--no-rewrite-scope", str(msg_file)]),
                0,
            )
            self.assertEqual(msg_file.read_text(encoding="utf-8"), raw)

    def test_cli_fails_when_only_stripped_coauthor_existed_in_body(self) -> None:
        """验证正文仅含被剥离的署名时命令行返回失败且写回已改写标题。"""
        with tempfile.TemporaryDirectory() as directory:
            msg_file = Path(directory) / "COMMIT_EDITMSG"
            msg_file.write_text(
                "fix(api): 修复超时\n\nCo-authored-by: Cursor <cursoragent@cursor.com>\n",
                encoding="utf-8",
            )
            stderr = io.StringIO()
            with patch("sys.stderr", stderr):
                code = main([str(msg_file)])
            self.assertEqual(code, 1)
            self.assertIn("Commit 必须包含正文", stderr.getvalue())
            self.assertEqual(msg_file.read_text(encoding="utf-8"), "fix: (api) 修复超时\n")


if __name__ == "__main__":
    unittest.main()
