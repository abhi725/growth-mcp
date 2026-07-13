"""Check: does robots.txt block AI crawlers?

Sites are often invisible in AI answers simply because GPTBot / ClaudeBot /
PerplexityBot are disallowed — sometimes unintentionally via a wildcard rule.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register

AI_BOTS = ["GPTBot", "ClaudeBot", "PerplexityBot", "OAI-SearchBot", "Google-Extended"]

WEIGHT = 0.20


def _parse_blocked(robots: str) -> tuple[list[str], bool]:
    """Return (explicitly blocked AI bots, wildcard-blocks-everything)."""
    blocked: set[str] = set()
    wildcard_blocked = False
    current: set[str] = set()
    last_was_agent = False
    for raw in robots.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if not last_was_agent:
                current = set()
            current.add(value.lower())
            last_was_agent = True
            continue
        last_was_agent = False
        if key == "disallow" and value == "/":
            if "*" in current:
                wildcard_blocked = True
            for bot in AI_BOTS:
                if bot.lower() in current:
                    blocked.add(bot)
    return [b for b in AI_BOTS if b in blocked], wildcard_blocked


@register
def ai_crawler_access(ctx: AuditContext) -> CheckResult:
    if ctx.robots_txt is None:
        return CheckResult(
            id="ai_crawler_access",
            name="AI crawler access (robots.txt)",
            passed=True,
            score=1.0,
            weight=WEIGHT,
            evidence="No robots.txt found — AI crawlers are not blocked",
        )

    blocked, wildcard = _parse_blocked(ctx.robots_txt)
    if blocked:
        return CheckResult(
            id="ai_crawler_access",
            name="AI crawler access (robots.txt)",
            passed=False,
            score=0.0,
            weight=WEIGHT,
            evidence=f"robots.txt explicitly blocks AI crawlers: {', '.join(blocked)} — "
            "this is often why a site never appears in AI answers",
            fix="Remove the Disallow rules for AI crawlers you want citing you "
            "(GPTBot, ClaudeBot, PerplexityBot, OAI-SearchBot)",
        )
    if wildcard:
        return CheckResult(
            id="ai_crawler_access",
            name="AI crawler access (robots.txt)",
            passed=False,
            score=0.3,
            weight=WEIGHT,
            evidence="robots.txt disallows ALL crawlers ('User-agent: *' / 'Disallow: /') — "
            "AI crawlers are blocked along with everything else",
            fix="Allow crawling of public pages, or add explicit Allow groups for AI crawlers",
        )
    return CheckResult(
        id="ai_crawler_access",
        name="AI crawler access (robots.txt)",
        passed=True,
        score=1.0,
        weight=WEIGHT,
        evidence="robots.txt does not block major AI crawlers",
    )
