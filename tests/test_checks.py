from pathlib import Path

from growth_mcp.checks import CHECK_REGISTRY, AuditContext
from growth_mcp.core.page import parse_page
from growth_mcp.core.scoring import SCORING_VERSION, aggregate, run_checks

FIXTURES = Path(__file__).parent / "fixtures"


def _ctx(fixture: str, **kwargs) -> AuditContext:
    html = (FIXTURES / fixture).read_text(encoding="utf-8")
    page = parse_page("https://example.com/", html)
    return AuditContext(page=page, **kwargs)


def _result(ctx: AuditContext, check_id: str):
    return next(r for r in run_checks(ctx) if r.id == check_id)


def test_registry_has_fifteen_checks():
    assert len(CHECK_REGISTRY) == 15


def test_weights_sum_to_one():
    results = run_checks(_ctx("good.html"))
    assert abs(sum(r.weight for r in results) - 1.0) < 1e-9


def test_every_check_returns_bounded_score():
    for result in run_checks(_ctx("good.html")):
        assert 0.0 <= result.score <= 1.0
        assert result.evidence


def test_good_page_scores_high():
    report = aggregate(run_checks(_ctx("good.html", llms_txt_found=True, sitemap_found=True)))
    assert report["score"] >= 85
    assert report["scoring_version"] == SCORING_VERSION


def test_bad_page_scores_low():
    report = aggregate(run_checks(_ctx("bad.html")))
    assert report["score"] <= 40
    assert "structured_data" in report["failed"]
    assert "js_dependency" in report["failed"]
    assert "faq_content" in report["failed"]
    assert report["fixes"]  # failing checks must offer remediation


def test_spa_shell_detected_as_js_dependent():
    result = _result(_ctx("bad.html"), "js_dependency")
    assert not result.passed
    assert result.score == 0.0  # SPA root + thin text = hard fail


def test_ai_crawler_block_detected():
    robots = "User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"
    result = _result(_ctx("good.html", robots_txt=robots), "ai_crawler_access")
    assert not result.passed
    assert "GPTBot" in result.evidence


def test_wildcard_block_detected():
    robots = "User-agent: *\nDisallow: /\n"
    result = _result(_ctx("good.html", robots_txt=robots), "ai_crawler_access")
    assert not result.passed


def test_permissive_robots_passes():
    robots = "User-agent: *\nDisallow: /admin/\n"
    result = _result(_ctx("good.html", robots_txt=robots), "ai_crawler_access")
    assert result.passed


def test_faq_schema_detected():
    result = _result(_ctx("good.html"), "faq_content")
    assert result.passed
    assert "FAQPage" in result.evidence


def test_question_headings_detected():
    result = _result(_ctx("good.html"), "question_headings")
    assert result.passed


def test_answer_first_detected():
    result = _result(_ctx("good.html"), "answer_first")
    assert result.passed


def test_author_signals_detected():
    result = _result(_ctx("good.html"), "author_signals")
    assert result.passed
    assert "Example Cloud Team" in result.evidence


def test_freshness_dates_detected():
    result = _result(_ctx("good.html"), "freshness")
    assert result.passed


def test_factual_density_detected():
    result = _result(_ctx("good.html"), "factual_density")
    assert result.passed


def test_extractable_formats_detected():
    result = _result(_ctx("good.html"), "extractable_formats")
    assert result.passed
    assert "list" in result.evidence


def test_bad_page_has_no_eeat_signals():
    results = run_checks(_ctx("bad.html"))
    by_id = {r.id: r for r in results}
    assert not by_id["author_signals"].passed
    assert not by_id["freshness"].passed
    assert not by_id["question_headings"].passed
    assert not by_id["answer_first"].passed
    assert not by_id["extractable_formats"].passed
    assert not by_id["sitemap"].passed


def test_noindex_kills_snippet_eligibility():
    html = (FIXTURES / "good.html").read_text(encoding="utf-8").replace(
        '<meta name="author"', '<meta name="robots" content="noindex"><meta name="author"'
    )
    page = parse_page("https://example.com/", html)
    result = _result(AuditContext(page=page), "snippet_directives")
    assert not result.passed
    assert result.score == 0.0
