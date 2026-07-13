"""Audit orchestration: fetch → parse → run checks → aggregate. Tools call these."""

from __future__ import annotations

import asyncio
import re
from urllib.parse import urlparse

from growth_mcp.checks.base import AuditContext
from growth_mcp.core.fetcher import fetch
from growth_mcp.core.page import parse_page
from growth_mcp.core.scoring import aggregate, run_checks


def _origin(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"


def _looks_like_llms_txt(text: str) -> bool:
    """Guard against SPA servers that return index.html for any path."""
    head = text[:500].lstrip().lower()
    return not (head.startswith("<!doctype") or "<html" in head)


async def audit_url(url: str) -> dict:
    """Full AI-readiness audit of a single page."""
    page_res = await fetch(url)
    if not page_res.ok:
        return {
            "status": "error",
            "url": url,
            "reason": page_res.error or f"HTTP {page_res.status}",
        }

    page = parse_page(page_res.final_url, page_res.text, page_res.status)
    base = _origin(page_res.final_url)
    robots_res, llms_res, sitemap_res = await asyncio.gather(
        fetch(base + "/robots.txt"),
        fetch(base + "/llms.txt"),
        fetch(base + "/sitemap.xml"),
    )

    robots_txt = robots_res.text if robots_res.ok else None
    sitemap_found = (
        sitemap_res.ok and ("<urlset" in sitemap_res.text or "<sitemapindex" in sitemap_res.text)
    ) or bool(robots_txt and "sitemap:" in robots_txt.lower())

    ctx = AuditContext(
        page=page,
        robots_txt=robots_txt,
        llms_txt_found=llms_res.ok and _looks_like_llms_txt(llms_res.text),
        sitemap_found=sitemap_found,
    )
    report = aggregate(run_checks(ctx))
    return {"status": "ok", "url": page_res.final_url, **report}


async def compare_urls(url_a: str, url_b: str) -> dict:
    """Audit two pages and diff the results — the 'you vs competitor' view."""
    report_a, report_b = await asyncio.gather(audit_url(url_a), audit_url(url_b))
    if report_a["status"] != "ok" or report_b["status"] != "ok":
        return {"status": "error", "a": report_a, "b": report_b}

    checks_b = {c["id"]: c for c in report_b["checks"]}
    differences = []
    for check_a in report_a["checks"]:
        check_b = checks_b.get(check_a["id"])
        if check_b and check_a["passed"] != check_b["passed"]:
            leader = "a" if check_a["passed"] else "b"
            differences.append(
                {
                    "check": check_a["id"],
                    "leader": leader,
                    "a": check_a["evidence"],
                    "b": check_b["evidence"],
                }
            )

    score_a, score_b = report_a["score"], report_b["score"]
    return {
        "status": "ok",
        "a": {"url": report_a["url"], "score": score_a, "grade": report_a["grade"]},
        "b": {"url": report_b["url"], "score": score_b, "grade": report_b["grade"]},
        "winner": report_a["url"] if score_a > score_b else report_b["url"] if score_b > score_a else "tie",
        "score_gap": abs(score_a - score_b),
        "differences": differences,
        "fixes_for_a": report_a["fixes"],
        "fixes_for_b": report_b["fixes"],
        "scoring_version": report_a["scoring_version"],
    }


async def llms_txt_report(domain: str) -> dict:
    """Fetch and validate a site's llms.txt against the llmstxt.org format."""
    base = _origin(domain)
    url = base + "/llms.txt"
    res = await fetch(url)

    if not res.ok:
        return {
            "found": False,
            "url": url,
            "reason": res.error or f"HTTP {res.status}",
            "fix": "Create an llms.txt at the site root: '# Site Name', a '> summary' "
            "blockquote, then '## Sections' with [Title](url): description links "
            "to your key pages (see llmstxt.org)",
        }
    if not _looks_like_llms_txt(res.text):
        return {
            "found": False,
            "url": url,
            "reason": "Server returned an HTML page (likely an SPA fallback), not a plain-text llms.txt",
            "fix": "Serve a real plain-text llms.txt at /llms.txt instead of the HTML fallback",
        }

    lines = res.text.splitlines()
    first = next((line for line in lines if line.strip()), "")
    issues = []
    if not first.startswith("# "):
        issues.append("First line should be an H1 title: '# Site Name'")
    if not any(line.strip().startswith(">") for line in lines[:10]):
        issues.append("Add a one-line blockquote summary ('> ...') after the title")
    links = re.findall(r"\[[^\]]+\]\([^)]+\)", res.text)
    if not links:
        issues.append("No markdown links found — list key pages as [Title](url): description")

    return {
        "found": True,
        "url": url,
        "valid": not issues,
        "title": first.lstrip("# ").strip() or None,
        "sections": sum(1 for line in lines if line.startswith("## ")),
        "links": len(links),
        "issues": issues,
    }


async def onpage_seo_report(url: str) -> dict:
    """Classic on-page SEO audit of a single page."""
    res = await fetch(url)
    if not res.ok:
        return {"status": "error", "url": url, "reason": res.error or f"HTTP {res.status}"}

    page = parse_page(res.final_url, res.text, res.status)
    issues = []
    h1s = [text for level, text in page.headings if level == 1]

    if not page.title:
        issues.append("Missing <title>")
    elif not 15 <= len(page.title) <= 70:
        issues.append(f"<title> is {len(page.title)} chars (aim for 15–70)")
    if not page.meta_description:
        issues.append("Missing meta description")
    elif not 50 <= len(page.meta_description) <= 160:
        issues.append(f"Meta description is {len(page.meta_description)} chars (aim for 50–160)")
    if len(h1s) != 1:
        issues.append(f"{len(h1s)} H1 tags (should be exactly one)")
    if not page.canonical:
        issues.append("Missing canonical link")
    if page.images_total and page.images_with_alt < page.images_total:
        issues.append(f"{page.images_total - page.images_with_alt}/{page.images_total} images missing alt text")
    if not page.og_tags:
        issues.append("No Open Graph tags (og:title, og:description, og:image)")

    return {
        "status": "ok",
        "url": res.final_url,
        "title": page.title,
        "title_length": len(page.title or ""),
        "meta_description": page.meta_description,
        "meta_description_length": len(page.meta_description or ""),
        "h1_tags": h1s,
        "canonical": page.canonical,
        "og_tags": page.og_tags,
        "word_count": page.word_count,
        "images": {"total": page.images_total, "with_alt": page.images_with_alt},
        "links": {"internal": page.links_internal, "external": page.links_external},
        "issues": issues,
    }
