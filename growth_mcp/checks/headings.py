"""Check: heading hierarchy — AI extractors lean heavily on heading structure."""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def headings(ctx: AuditContext) -> CheckResult:
    hs = ctx.page.headings
    h1_count = sum(1 for level, _ in hs if level == 1)

    skipped = False
    prev_level = 0
    for level, _ in hs:
        if prev_level and level > prev_level + 1:
            skipped = True
            break
        prev_level = level

    problems = []
    if h1_count == 0:
        problems.append("no H1")
    elif h1_count > 1:
        problems.append(f"{h1_count} H1s (should be exactly one)")
    if skipped:
        problems.append("skipped heading levels (e.g. H2 → H4)")
    if not hs:
        problems = ["no headings at all"]

    if not problems:
        return CheckResult(
            id="headings",
            name="Heading hierarchy",
            passed=True,
            score=1.0,
            weight=0.05,
            evidence=f"{len(hs)} headings with exactly one H1 and a sane hierarchy",
        )

    score = 0.5 if (h1_count == 1 or (hs and not skipped)) else 0.0
    return CheckResult(
        id="headings",
        name="Heading hierarchy",
        passed=False,
        score=score,
        weight=0.05,
        evidence=f"Heading issues: {'; '.join(problems)}",
        fix="Use exactly one H1 that states the page topic, then H2/H3 in order — "
        "AI answer engines use headings to segment and quote your content",
    )
