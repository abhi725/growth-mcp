"""Check: question-based headings — sections titled the way users prompt AI.

If a page has a section "How does X work?" and someone asks Perplexity
"how does X work?", that page is positioned for the citation.
"""

from __future__ import annotations

from growth_mcp.checks.base import AuditContext, CheckResult, register

_QUESTION_STARTS = (
    "what", "how", "why", "when", "where", "which", "who",
    "can", "does", "do", "is", "are", "should", "will",
)


def is_question(text: str) -> bool:
    stripped = text.strip()
    return stripped.endswith("?") or stripped.lower().startswith(_QUESTION_STARTS)


@register
def question_headings(ctx: AuditContext) -> CheckResult:
    subheads = [t for level, t in ctx.page.headings if level >= 2]
    questions = [t for t in subheads if is_question(t)]

    if len(questions) >= 2:
        return CheckResult(
            id="question_headings",
            name="Question-based headings",
            passed=True,
            score=1.0,
            weight=0.05,
            evidence=f"{len(questions)} question-style headings (e.g. \"{questions[0]}\") — "
            "matches how users phrase AI prompts",
        )
    if len(questions) == 1:
        return CheckResult(
            id="question_headings",
            name="Question-based headings",
            passed=False,
            score=0.5,
            weight=0.05,
            evidence=f"Only one question-style heading found (\"{questions[0]}\")",
            fix="Turn more H2/H3 headings into the actual questions users ask about your topic",
        )
    return CheckResult(
        id="question_headings",
        name="Question-based headings",
        passed=False,
        score=0.0,
        weight=0.05,
        evidence="No question-style H2/H3 headings — sections don't mirror user prompts",
        fix='Rephrase key section headings as questions ("How does X work?", "What does X cost?") '
        "so they match the prompts users type into AI engines",
    )
