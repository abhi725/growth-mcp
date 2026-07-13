"""Deterministic, weighted, versioned scoring over the check registry."""

from __future__ import annotations

from growth_mcp.checks.base import CHECK_REGISTRY, AuditContext, CheckResult

# Bump when check weights or scoring logic change, so score shifts are explainable.
# 2.0: added answer-optimization, citation-format and E-E-A-T checks (15 checks total);
#      weights rebalanced across access/structure/content/trust dimensions.
SCORING_VERSION = "2.0"


def run_checks(ctx: AuditContext) -> list[CheckResult]:
    return [check(ctx) for check in CHECK_REGISTRY]


def _grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def aggregate(results: list[CheckResult]) -> dict:
    total_weight = sum(r.weight for r in results) or 1.0
    score = round(100 * sum(r.score * r.weight for r in results) / total_weight)
    return {
        "score": score,
        "grade": _grade(score),
        "scoring_version": SCORING_VERSION,
        "passed": [r.id for r in results if r.passed],
        "failed": [r.id for r in results if not r.passed],
        "checks": [r.to_dict() for r in results],
        "fixes": [r.fix for r in results if r.fix and not r.passed],
    }
