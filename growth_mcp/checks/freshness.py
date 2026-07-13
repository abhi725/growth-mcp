"""Check: freshness signals — visible publish/update dates.

Recently-updated content earns measurably more AI citations (Perplexity
reportedly favors content updated within ~30 days). At minimum a page
should declare machine-readable dates.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from growth_mcp.checks.base import AuditContext, CheckResult, register

STALE_AFTER = timedelta(days=548)  # ~18 months


def _parse(value: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@register
def freshness(ctx: AuditContext) -> CheckResult:
    page = ctx.page
    candidates = [page.modified_time, page.published_time, *page.time_datetimes]
    for block in page.jsonld_blocks:
        candidates.extend(
            str(block[key]) for key in ("dateModified", "datePublished") if block.get(key)
        )
    candidates = [c for c in candidates if c]

    if not candidates:
        return CheckResult(
            id="freshness",
            name="Freshness signals (dates)",
            passed=False,
            score=0.0,
            weight=0.07,
            evidence="No machine-readable dates (article:modified_time, dateModified, <time>) — "
            "AI engines can't tell if this content is current",
            fix="Declare article:published_time / article:modified_time meta tags and "
            "dateModified in JSON-LD; keep key pages visibly updated",
        )

    parsed = [dt for c in candidates if (dt := _parse(c))]
    if parsed:
        newest = max(parsed)
        age_days = (datetime.now(timezone.utc) - newest).days
        if age_days <= STALE_AFTER.days:
            return CheckResult(
                id="freshness",
                name="Freshness signals (dates)",
                passed=True,
                score=1.0,
                weight=0.07,
                evidence=f"Machine-readable dates present; newest is {age_days} day(s) old",
            )
        return CheckResult(
            id="freshness",
            name="Freshness signals (dates)",
            passed=True,
            score=0.7,
            weight=0.07,
            evidence=f"Dates present but newest is {age_days} days old — content may look stale "
            "to recency-weighted engines",
            fix="Refresh and re-date key pages — recently-updated content is cited more",
        )
    return CheckResult(
        id="freshness",
        name="Freshness signals (dates)",
        passed=True,
        score=0.6,
        weight=0.07,
        evidence="Date markup present but not in a parseable ISO format",
        fix="Use ISO-8601 dates (e.g. 2026-07-13) in date meta tags and JSON-LD",
    )
