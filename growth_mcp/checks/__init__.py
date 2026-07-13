"""Importing each check module registers it in CHECK_REGISTRY."""

from growth_mcp.checks import (  # noqa: F401 — imports register the checks
    ai_crawler_access,
    answer_first,
    author_signals,
    extractable_formats,
    factual_density,
    faq_content,
    freshness,
    headings,
    js_dependency,
    llms_txt,
    meta_quality,
    question_headings,
    sitemap,
    snippet_directives,
    structured_data,
)
from growth_mcp.checks.base import (  # noqa: F401
    CHECK_REGISTRY,
    AuditContext,
    CheckResult,
    register,
)
