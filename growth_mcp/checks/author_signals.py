"""Check: author / E-E-A-T signals — who stands behind this content?

AI engines weight expertise and attribution; anonymous content is
cited less than content with a named, credentialed author.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


def _jsonld_author(blocks: list[dict]) -> str | None:
    for block in blocks:
        author = block.get("author")
        if isinstance(author, dict) and author.get("name"):
            return str(author["name"])
        if isinstance(author, str) and author.strip():
            return author
        if "Person" in str(block.get("@type")) and block.get("name"):
            return str(block["name"])
    return None


@register
def author_signals(ctx: AuditContext) -> CheckResult:
    author = ctx.page.meta_author or _jsonld_author(ctx.page.jsonld_blocks)
    if author:
        return CheckResult(
            id="author_signals",
            name="Author / E-E-A-T signals",
            passed=True,
            score=1.0,
            weight=0.08,
            evidence=f'Author attribution found ("{author}") — content has a named source',
        )
    return CheckResult(
        id="author_signals",
        name="Author / E-E-A-T signals",
        passed=False,
        score=0.0,
        weight=0.08,
        evidence="No author attribution (no meta author, no author in JSON-LD)",
        fix="Attribute content to a named author: add a byline, a meta author tag, and an "
        "author field (with credentials) in your Article/Organization JSON-LD",
    )
