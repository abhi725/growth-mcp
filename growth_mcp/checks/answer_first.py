"""Check: answer-first structure — a concise, quotable answer near the top.

AI engines skip pages that bury the answer under 500 words of preamble;
they cite sources that answer directly, then elaborate.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def answer_first(ctx: AuditContext) -> CheckResult:
    para = ctx.page.first_paragraph
    if para is None:
        return CheckResult(
            id="answer_first",
            name="Answer-first structure",
            passed=False,
            score=0.0,
            weight=0.05,
            evidence="No substantive opening paragraph found in the raw HTML",
            fix="Open the page with a 2–4 sentence paragraph that directly answers the "
            "page's core question — AI engines quote exactly this kind of passage",
        )

    words = len(para.split())
    if words <= 120:
        return CheckResult(
            id="answer_first",
            name="Answer-first structure",
            passed=True,
            score=1.0,
            weight=0.05,
            evidence=f"Opens with a concise {words}-word paragraph — a quotable direct answer",
        )
    return CheckResult(
        id="answer_first",
        name="Answer-first structure",
        passed=False,
        score=0.5,
        weight=0.05,
        evidence=f"Opening paragraph is {words} words — too long to be lifted as a direct answer",
        fix="Lead with a short (2–4 sentence) summary answer, then expand below it",
    )
