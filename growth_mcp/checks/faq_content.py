"""Check: FAQ content — FAQPage schema or Q&A-structured sections.

FAQ-structured content maps directly onto how users prompt AI engines;
studies report ~20% higher citation likelihood with proper FAQ markup.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register
from growth_mcp.checks.question_headings import is_question


@register
def faq_content(ctx: AuditContext) -> CheckResult:
    has_faq_schema = any(
        "FAQPage" in str(b.get("@type")) for b in ctx.page.jsonld_blocks
    )
    question_hs = [t for level, t in ctx.page.headings if level >= 2 and is_question(t)]

    if has_faq_schema:
        return CheckResult(
            id="faq_content",
            name="FAQ content",
            passed=True,
            score=1.0,
            weight=0.08,
            evidence="FAQPage JSON-LD schema found — questions and answers are machine-readable",
        )
    if len(question_hs) >= 3:
        return CheckResult(
            id="faq_content",
            name="FAQ content",
            passed=True,
            score=0.7,
            weight=0.08,
            evidence=f"{len(question_hs)} Q&A-style headings found, but no FAQPage schema",
            fix="Wrap your Q&A content in FAQPage JSON-LD so AI engines can extract it directly",
        )
    return CheckResult(
        id="faq_content",
        name="FAQ content",
        passed=False,
        score=0.0,
        weight=0.08,
        evidence="No FAQPage schema and no Q&A-structured sections found",
        fix="Add an FAQ section answering the real questions users ask AI about your "
        "topic, and mark it up with FAQPage JSON-LD",
    )
