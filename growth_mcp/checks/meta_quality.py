"""Check: title and meta description quality."""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def meta_quality(ctx: AuditContext) -> CheckResult:
    title = ctx.page.title or ""
    desc = ctx.page.meta_description or ""

    title_ok = 15 <= len(title) <= 70
    desc_ok = 50 <= len(desc) <= 160

    notes = []
    if not title:
        notes.append("missing <title>")
    elif not title_ok:
        notes.append(f"<title> is {len(title)} chars (aim for 15–70)")
    if not desc:
        notes.append("missing meta description")
    elif not desc_ok:
        notes.append(f"meta description is {len(desc)} chars (aim for 50–160)")

    score = (0.5 if title_ok else 0.0) + (0.5 if desc_ok else 0.0)
    passed = title_ok and desc_ok

    return CheckResult(
        id="meta_quality",
        name="Title & meta description",
        passed=passed,
        score=score,
        weight=0.05,
        evidence=(
            f"Title ({len(title)} chars) and meta description ({len(desc)} chars) look good"
            if passed
            else f"Issues: {'; '.join(notes)}"
        ),
        fix=None
        if passed
        else "Write a 15–70 char title and a 50–160 char meta description that state "
        "what the page offers — AI engines quote these when citing you",
    )
