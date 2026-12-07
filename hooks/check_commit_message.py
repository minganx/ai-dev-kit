#!/usr/bin/env python3
"""规范化并检查 Commit message。

在 commit-msg 阶段原地完成三项机械处理：
1. 将 Conventional Commits 标题中的 `type(scope): 描述` 改写为 `type: (scope) 描述`；
2. 按白名单策略剥离未放行的 `Co-authored-by` 署名行；
3. 检查 Commit 标题与正文非空且不包含未清理的占位符。
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

PLACEHOLDER_PATTERN = re.compile(r"<[^>\n]+>|\b(?:TODO|TBD)\b|待补充|占位", re.IGNORECASE)
SPECIAL_SUBJECT_PREFIXES = ("Merge ", "Revert ", "fixup! ", "squash! ", "amend! ", "bump: ")
SCOPE_SUBJECT_PATTERN = re.compile(
    r"^(?P<type>[a-z][a-z0-9_-]*)\((?P<scope>[^)\n]+)\)(?P<breaking>!?):\s*(?P<desc>.+?)\s*$"
)
COAUTHOR_LINE_PATTERN = re.compile(r"^\s*Co-authored-by:\s*(?P<value>.+?)\s*$", re.IGNORECASE)
EMAIL_IN_BRACKETS_PATTERN = re.compile(r"<(?P<email>[^<>\s@]+@[^<>\s@]+)>")
GIT_TRAILER_PATTERN = re.compile(
    r"^\s*(?:Co-authored-by|Signed-off-by|Reviewed-by|Acked-by|Tested-by|Reported-by):\s*.+$",
    re.IGNORECASE,
)


def _is_comment(line: str) -> bool:
    """判断一行是否为 Git 提交注释行。

    Args:
        line: 单行提交文本。

    Returns:
        行首去除空白后以 `#` 开头时返回 True，否则返回 False。
    """
    return line.lstrip().startswith("#")


def _extract_coauthor_email(line: str) -> str | None:
    """从 `Co-authored-by` 行中提取标准化后的小写邮箱。

    Args:
        line: 单行提交文本。

    Returns:
        命中 `Co-authored-by` 且包含 `<email>` 时返回小写邮箱字符串；否则返回 None。
    """
    match = COAUTHOR_LINE_PATTERN.match(line)
    if not match:
        return None
    email_match = EMAIL_IN_BRACKETS_PATTERN.search(match.group("value"))
    if not email_match:
        return None
    return email_match.group("email").strip().casefold()


def _should_strip_coauthor(
    line: str,
    allowed_domains: frozenset[str],
    allowed_emails: frozenset[str],
) -> bool:
    """判断单行是否为需要剥离的 `Co-authored-by` 署名行。

    采用白名单放行策略：仅当署名邮箱命中允许邮箱或允许域名时保留，其余一律剥离。

    Args:
        line: 单行提交文本。
        allowed_domains: 允许放行的邮箱域名集合（小写、不含 `@`）。
        allowed_emails: 允许放行的完整邮箱集合（小写）。

    Returns:
        需要剥离该行时返回 True，否则返回 False。
    """
    if not COAUTHOR_LINE_PATTERN.match(line):
        return False
    email = _extract_coauthor_email(line)
    if email is None:
        return True
    if email in allowed_emails:
        return False
    domain = email.rsplit("@", 1)[-1]
    return domain not in allowed_domains


def _rewrite_subject_scope(subject: str) -> str:
    """将标题中的 `type(scope): 描述` 改写为 `type: (scope) 描述`。

    保留破坏性变更标记 `!`，并跳过 Merge、Revert、fixup! 等自动提交标题。

    Args:
        subject: Commit 标题行。

    Returns:
        改写后的标题行；不匹配改写条件时原样返回。
    """
    stripped = subject.strip()
    if stripped.startswith(SPECIAL_SUBJECT_PREFIXES):
        return subject
    match = SCOPE_SUBJECT_PATTERN.match(stripped)
    if not match:
        return subject
    scope = match.group("scope").strip()
    if not scope:
        return subject
    return f"{match.group('type')}{match.group('breaking')}: ({scope}) {match.group('desc')}"


def normalize_message(
    message: str,
    *,
    strip_coauthors: bool = True,
    allowed_coauthor_domains: Sequence[str] = (),
    allowed_coauthor_emails: Sequence[str] = (),
    rewrite_scope: bool = True,
) -> str:
    """按约定原地规范化 Commit message，保留 Git 注释行与白名单署名。

    Args:
        message: 从 Git 提交信息文件读取的原始文本。
        strip_coauthors: 是否启用 `Co-authored-by` 白名单剥离。
        allowed_coauthor_domains: 允许保留的署名邮箱域名列表（如 `company.com`）。
        allowed_coauthor_emails: 允许保留的完整署名邮箱列表（如 `alice@company.com`）。
        rewrite_scope: 是否将 `type(scope):` 改写为 `type: (scope)`。

    Returns:
        规范化后的 Commit message 文本。
    """
    had_trailing_newline = message.endswith("\n")
    lines = message.splitlines()

    if rewrite_scope:
        for index, line in enumerate(lines):
            if _is_comment(line) or not line.strip():
                continue
            lines[index] = _rewrite_subject_scope(line)
            break

    if strip_coauthors:
        normalized_domains = frozenset(
            domain.strip().lstrip("@").casefold()
            for domain in allowed_coauthor_domains
            if domain.strip().lstrip("@")
        )
        normalized_emails = frozenset(
            email.strip().casefold()
            for email in allowed_coauthor_emails
            if email.strip()
        )
        cleaned: list[str] = []
        removed_any = False
        for line in lines:
            if not _is_comment(line) and _should_strip_coauthor(
                line, normalized_domains, normalized_emails
            ):
                removed_any = True
                continue
            cleaned.append(line)
        if removed_any:
            first_comment = next(
                (idx for idx, line in enumerate(cleaned) if _is_comment(line)),
                len(cleaned),
            )
            content_part = cleaned[:first_comment]
            comment_part = cleaned[first_comment:]
            while content_part and not content_part[-1].strip():
                content_part.pop()
            lines = content_part + comment_part

    result = "\n".join(lines)
    if had_trailing_newline:
        result += "\n"
    return result


def _strip_comments(message: str) -> list[str]:
    """移除 Git 注释行并清理行尾空白。

    Args:
        message: Commit message 文本。

    Returns:
        仅包含非注释行的字符串列表。
    """
    return [line.rstrip() for line in message.splitlines() if not _is_comment(line)]


def validate_message(message: str) -> list[str]:
    """执行 Commit message 的机械质量校验。

    校验内容：标题非空、剔除标准 Git trailer 后正文非空、正文不含占位符。
    对于 Merge、Revert、fixup!、squash!、amend! 及 commitizen 自动发版（bump: ）标题直接放行。

    Args:
        message: 待校验的 Commit message 文本。

    Returns:
        错误说明列表；通过校验时返回空列表。
    """
    lines = _strip_comments(message)
    if not lines or not lines[0].strip():
        return ["缺少 Commit subject。"]
    if lines[0].strip().startswith(SPECIAL_SUBJECT_PREFIXES):
        return []

    body_lines = [line for line in lines[1:] if not GIT_TRAILER_PATTERN.match(line)]
    body = "\n".join(body_lines).strip()
    if not body:
        return ["Commit 必须包含正文。"]

    errors: list[str] = []
    if PLACEHOLDER_PATTERN.search(body):
        errors.append("Commit 正文包含 TODO、TBD、待补充或尖括号占位符。")
    return errors


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。

    Returns:
        配置完成的 `ArgumentParser` 实例。
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message_file", type=Path, help="Git 提供的 Commit message 文件")
    parser.add_argument(
        "--allow-coauthor-domain",
        action="append",
        default=[],
        metavar="DOMAIN",
        help="允许保留的 Co-authored-by 邮箱域名（可重复传入，如 company.com）",
    )
    parser.add_argument(
        "--allow-coauthor-email",
        action="append",
        default=[],
        metavar="EMAIL",
        help="允许保留的 Co-authored-by 完整邮箱（可重复传入）",
    )
    parser.add_argument(
        "--keep-coauthors",
        action="store_true",
        help="保留所有 Co-authored-by 行，禁用白名单剥离",
    )
    parser.add_argument(
        "--no-rewrite-scope",
        action="store_true",
        help="禁用自动将 type(scope): 改写为 type: (scope)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Hook 命令行入口：原地规范化并校验提交信息文件。

    Args:
        argv: 可选命令行参数列表；为 None 时读取 `sys.argv[1:]`。

    Returns:
        进程退出码：校验通过返回 0，校验失败返回 1。
    """
    args = build_parser().parse_args(argv)
    original = args.message_file.read_text(encoding="utf-8")
    normalized = normalize_message(
        original,
        strip_coauthors=not args.keep_coauthors,
        allowed_coauthor_domains=args.allow_coauthor_domain,
        allowed_coauthor_emails=args.allow_coauthor_email,
        rewrite_scope=not args.no_rewrite_scope,
    )
    if normalized != original:
        args.message_file.write_text(normalized, encoding="utf-8")

    errors = validate_message(normalized)
    if not errors:
        return 0

    print("Commit message 检查失败：", file=sys.stderr)
    for error in errors:
        print(f"- {error}", file=sys.stderr)
    print("请补充说明问题、原因、修改和结果的有效正文。", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
