"""Check: JSON-LD structured data — how AI engines read your entities."""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register


@register
def structured_data(ctx: AuditContext) -> CheckResult:
    blocks = ctx.page.jsonld_blocks
    types = sorted({str(b.get("@type")) for b in blocks if b.get("@type")})

    if blocks and types:
        score, passed = 1.0, True
        evidence = f"Found {len(blocks)} JSON-LD block(s) with types: {', '.join(types)}"
        fix = None
    elif blocks:
        score, passed = 0.5, False
        evidence = f"Found {len(blocks)} JSON-LD block(s) but none declare an @type"
        fix = "Add an @type (Organization, FAQPage, Product, Article…) to your JSON-LD"
    else:
        score, passed = 0.0, False
        evidence = "No JSON-LD structured data found — AI engines can't reliably parse your entities"
        fix = "Add JSON-LD schema (Organization + FAQPage/Product/Article as relevant) to the page <head>"

    if ctx.page.jsonld_errors:
        evidence += f"; {ctx.page.jsonld_errors} block(s) contain invalid JSON"
        score = min(score, 0.5)
        passed = False
        fix = fix or "Fix the invalid JSON in your ld+json script block(s)"

    return CheckResult(
        id="structured_data",
        name="Structured data (JSON-LD)",
        passed=passed,
        score=score,
        weight=0.10,
        evidence=evidence,
        fix=fix,
    )
