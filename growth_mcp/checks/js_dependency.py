"""Check: is the content visible in raw HTML, or only after JavaScript renders?

Most AI crawlers do not execute JavaScript — content that only exists after a
client-side render is invisible to them.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register

MIN_WORDS = 200


@register
def js_dependency(ctx: AuditContext) -> CheckResult:
    words = ctx.page.word_count
    if words >= MIN_WORDS:
        return CheckResult(
            id="js_dependency",
            name="Content in raw HTML",
            passed=True,
            score=1.0,
            weight=0.10,
            evidence=f"{words} words of visible text in the raw HTML — AI crawlers can read it",
        )

    if ctx.page.spa_root_hint:
        evidence = (
            f"Only {words} words in raw HTML and a JS app root (#root/#app/#__next) was "
            "detected — content is likely rendered client-side and invisible to AI crawlers"
        )
        score = 0.0
    else:
        evidence = f"Only {words} words of visible text in raw HTML — thin for AI extraction"
        score = 0.3

    return CheckResult(
        id="js_dependency",
        name="Content in raw HTML",
        passed=False,
        score=score,
        weight=0.10,
        evidence=evidence,
        fix="Server-side render (SSR) or pre-render key pages so their text exists in the "
        "initial HTML — most AI crawlers never execute JavaScript",
    )
