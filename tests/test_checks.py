from pathlib import Path

from growth_mcp.checks import CHECK_REGISTRY, AuditContext
from growth_mcp.core.page import parse_page
from growth_mcp.core.scoring import SCORING_VERSION, aggregate, run_checks

FIXTURES = Path(__file__).parent / "fixtures"


def _ctx(fixture: str, **kwargs) -> AuditContext:
    html = (FIXTURES / fixture).read_text(encoding="utf-8")
    page = parse_page("https://example.com/", html)
    return AuditContext(page=page, **kwargs)


def test_registry_has_six_checks():
    assert len(CHECK_REGISTRY) == 6


def test_every_check_returns_bounded_score():
    for result in run_checks(_ctx("good.html")):
        assert 0.0 <= result.score <= 1.0
        assert result.evidence


def test_good_page_scores_high():
    report = aggregate(run_checks(_ctx("good.html", llms_txt_found=True)))
    assert report["score"] >= 85
    assert report["scoring_version"] == SCORING_VERSION
    assert not report["fixes"]


def test_bad_page_scores_low():
    report = aggregate(run_checks(_ctx("bad.html")))
    assert report["score"] <= 40
    assert "structured_data" in report["failed"]
    assert "js_dependency" in report["failed"]
    assert report["fixes"]  # failing checks must offer remediation


def test_spa_shell_detected_as_js_dependent():
    result = next(r for r in run_checks(_ctx("bad.html")) if r.id == "js_dependency")
    assert not result.passed
    assert result.score == 0.0  # SPA root + thin text = hard fail


def test_ai_crawler_block_detected():
    robots = "User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"
    result = next(
        r for r in run_checks(_ctx("good.html", robots_txt=robots))
        if r.id == "ai_crawler_access"
    )
    assert not result.passed
    assert "GPTBot" in result.evidence


def test_wildcard_block_detected():
    robots = "User-agent: *\nDisallow: /\n"
    result = next(
        r for r in run_checks(_ctx("good.html", robots_txt=robots))
        if r.id == "ai_crawler_access"
    )
    assert not result.passed


def test_permissive_robots_passes():
    robots = "User-agent: *\nDisallow: /admin/\n"
    result = next(
        r for r in run_checks(_ctx("good.html", robots_txt=robots))
        if r.id == "ai_crawler_access"
    )
    assert result.passed
