"""Check registry: every audit rule is a small pure function registered with @register.

To add a new check, create a file in growth_mcp/checks/, write a function that
takes an AuditContext and returns a CheckResult, decorate it with @register,
and import the module in growth_mcp/checks/__init__.py. Nothing else changes.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Callable

from growth_mcp.core.page import Page


@dataclass
class AuditContext:
    page: Page
    robots_txt: str | None = None
    llms_txt_found: bool = False
    sitemap_found: bool = False


@dataclass
class CheckResult:
    id: str
    name: str
    passed: bool
    score: float  # 0.0–1.0 contribution before weighting
    weight: float
    evidence: str  # WHY — the LLM uses this to explain the result
    fix: str | None = None  # actionable remediation when failing

    def to_dict(self) -> dict:
        return asdict(self)


CheckFn = Callable[[AuditContext], CheckResult]
CHECK_REGISTRY: list[CheckFn] = []


def register(fn: CheckFn) -> CheckFn:
    CHECK_REGISTRY.append(fn)
    return fn
