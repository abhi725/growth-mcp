"""Importing each check module registers it in CHECK_REGISTRY."""

from growth_mcp.checks import (  # noqa: F401 — imports register the checks
    ai_crawler_access,
    headings,
    js_dependency,
    llms_txt,
    meta_quality,
    structured_data,
)
from growth_mcp.checks.base import (  # noqa: F401
    CHECK_REGISTRY,
    AuditContext,
    CheckResult,
    register,
)
