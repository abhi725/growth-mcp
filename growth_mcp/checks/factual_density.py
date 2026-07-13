"""Check: factual density — specific numbers, stats and data points.

AI engines preferentially cite sources with concrete, verifiable figures
("99.95% uptime", "12,000 customers") over vague marketing copy.
"""

from __future__ import annotations

import re

from growth_mcp.checks.base import AuditContext, CheckResult, register

_NUMBER = re.compile(r"\b\d[\d,.]*%?\b")


@register
def factual_density(ctx: AuditContext) -> CheckResult:
    matches = _NUMBER.findall(ctx.page.text)
    count = len(matches)

    if count >= 5:
        return CheckResult(
            id="factual_density",
            name="Factual density (numbers/stats)",
            passed=True,
            score=min(count / 8, 1.0),
            weight=0.07,
            evidence=f"{count} numeric data points in the text — concrete facts AI engines can cite",
        )
    return CheckResult(
        id="factual_density",
        name="Factual density (numbers/stats)",
        passed=False,
        score=count / 10,
        weight=0.07,
        evidence=f"Only {count} numeric data point(s) — content reads as vague copy, not citable fact",
        fix="Add specific figures: exact percentages, prices, counts, dates and benchmark "
        "results — statistics are citation magnets for AI engines",
    )
