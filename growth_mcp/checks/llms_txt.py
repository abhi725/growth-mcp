"""Check: llms.txt — the emerging guide file for AI crawlers (llmstxt.org)."""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def llms_txt(ctx: AuditContext) -> CheckResult:
    if ctx.llms_txt_found:
        return CheckResult(
            id="llms_txt",
            name="llms.txt present",
            passed=True,
            score=1.0,
            weight=0.10,
            evidence="An llms.txt file was found at the site root",
        )
    return CheckResult(
        id="llms_txt",
        name="llms.txt present",
        passed=False,
        score=0.0,
        weight=0.10,
        evidence="No llms.txt found — AI crawlers have no curated guide to your site",
        fix="Add an llms.txt at the site root: '# Site Name', a '> summary' line, "
        "and '## Sections' with [Title](url) links to your key pages (see llmstxt.org)",
    )
