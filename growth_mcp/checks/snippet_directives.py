"""Check: robots meta directives — noindex/nosnippet silently kill citations.

A page that can't be indexed or snippeted can't be quoted by AI answer
engines, no matter how good the content is.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def snippet_directives(ctx: AuditContext) -> CheckResult:
    directives = (ctx.page.meta_robots or "").lower()

    if "noindex" in directives:
        return CheckResult(
            id="snippet_directives",
            name="Snippet eligibility (robots meta)",
            passed=False,
            score=0.0,
            weight=0.05,
            evidence=f'Meta robots is "{ctx.page.meta_robots}" — the page is excluded from '
            "indexing entirely, so it can never be cited",
            fix="Remove noindex from pages you want AI engines to cite",
        )
    if "nosnippet" in directives or "max-snippet:0" in directives.replace(" ", ""):
        return CheckResult(
            id="snippet_directives",
            name="Snippet eligibility (robots meta)",
            passed=False,
            score=0.2,
            weight=0.05,
            evidence=f'Meta robots is "{ctx.page.meta_robots}" — snippets are disabled, which '
            "blocks quotation in AI answers and AI Overviews",
            fix="Remove nosnippet / max-snippet:0 (or set a generous max-snippet) so answer "
            "engines may quote the page",
        )
    return CheckResult(
        id="snippet_directives",
        name="Snippet eligibility (robots meta)",
        passed=True,
        score=1.0,
        weight=0.05,
        evidence="No noindex/nosnippet directives — the page is eligible for AI citation",
    )
