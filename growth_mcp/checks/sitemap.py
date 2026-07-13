"""Check: XML sitemap — discovery speed for crawlers feeding AI indexes."""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def sitemap(ctx: AuditContext) -> CheckResult:
    if ctx.sitemap_found:
        return CheckResult(
            id="sitemap",
            name="XML sitemap",
            passed=True,
            score=1.0,
            weight=0.05,
            evidence="An XML sitemap was found — crawlers can discover and re-crawl content fast",
        )
    return CheckResult(
        id="sitemap",
        name="XML sitemap",
        passed=False,
        score=0.0,
        weight=0.05,
        evidence="No sitemap found at /sitemap.xml and none referenced in robots.txt",
        fix="Publish an XML sitemap with <lastmod> dates and reference it in robots.txt "
        "(Sitemap: https://yoursite.com/sitemap.xml)",
    )
