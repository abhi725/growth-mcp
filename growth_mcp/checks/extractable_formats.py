"""Check: lists and tables — the formats AI engines extract and cite most.

Listicle/comparison-style content accounts for roughly a quarter of all
AI citations; bullet lists, numbered steps and tables are trivially
extractable by answer engines.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def extractable_formats(ctx: AuditContext) -> CheckResult:
    lists = ctx.page.lists_count
    tables = ctx.page.tables_count

    if lists or tables:
        parts = []
        if lists:
            parts.append(f"{lists} list(s)")
        if tables:
            parts.append(f"{tables} table(s)")
        return CheckResult(
            id="extractable_formats",
            name="Extractable formats (lists/tables)",
            passed=True,
            score=1.0,
            weight=0.05,
            evidence=f"Found {' and '.join(parts)} — easy for AI engines to extract and quote",
        )
    return CheckResult(
        id="extractable_formats",
        name="Extractable formats (lists/tables)",
        passed=False,
        score=0.0,
        weight=0.05,
        evidence="No lists or tables — content is wall-of-text only",
        fix="Present steps, features and comparisons as bullet lists, numbered steps or "
        "tables — these formats dominate AI citations",
    )
