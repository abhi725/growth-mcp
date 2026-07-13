"""growth-mcp server: MCP glue only — tools and prompts. Logic lives in core/ and checks/."""

from __future__ import annotations

import argparse

from mcp.server.fastmcp import FastMCP

from growth_mcp.core.audit import audit_url, compare_urls, llms_txt_report, onpage_seo_report

mcp = FastMCP("growth-mcp")


@mcp.tool()
async def audit_ai_readiness(url: str) -> dict:
    """Audit a web page for AI-search (GEO) readiness: can ChatGPT, Perplexity, Claude and
    Google AI Overviews read, parse and cite this page? Returns a 0-100 score, per-check
    evidence, and a prioritized fix list. 15 checks across four dimensions: access
    (AI-crawler robots rules, JS-rendered-content risk, noindex/nosnippet, sitemap),
    structure (JSON-LD, headings, title/meta, llms.txt), citation-ready content (FAQ
    schema, question headings, answer-first, lists/tables, factual density), and
    trust/E-E-A-T (author attribution, freshness dates)."""
    return await audit_url(url)


@mcp.tool()
async def compare_ai_readiness(url_a: str, url_b: str) -> dict:
    """Compare the AI-search readiness of two pages (e.g. your site vs a competitor).
    Returns both scores, the winner, the score gap, which checks differ and why,
    and fix lists for each side."""
    return await compare_urls(url_a, url_b)


@mcp.tool()
async def check_llms_txt(domain: str) -> dict:
    """Check whether a domain serves an llms.txt file (the emerging llmstxt.org standard
    that guides AI crawlers) and validate its format: H1 title, blockquote summary,
    sections and markdown links."""
    return await llms_txt_report(domain)


@mcp.tool()
async def audit_onpage_seo(url: str) -> dict:
    """Classic on-page SEO audit of a single page: title and meta description quality,
    H1 usage, canonical link, Open Graph tags, image alt coverage, internal/external
    link counts, word count — with a list of concrete issues found."""
    return await onpage_seo_report(url)


@mcp.prompt()
def full_site_audit(url: str) -> str:
    """Run a complete marketing audit of a page and present prioritized fixes."""
    return (
        f"Run audit_ai_readiness and audit_onpage_seo on {url}, and check_llms_txt on its "
        "domain. Then present: (1) the overall AI-readiness score and grade, (2) the top 3 "
        "most impactful problems, (3) a prioritized fix list with rough effort estimates "
        "(quick win / medium / large). Be specific and actionable — quote the evidence."
    )


@mcp.prompt()
def compare_with_competitor(my_url: str, competitor_url: str) -> str:
    """Compare your page against a competitor's for AI-search visibility."""
    return (
        f"Run compare_ai_readiness with url_a={my_url} and url_b={competitor_url}. Present a "
        "side-by-side scoreboard, explain each check where the two sites differ, and finish "
        "with the 3 fixes that would most improve the losing side. Keep it punchy and shareable."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="growth-mcp — marketing analysis MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="stdio for local clients (default); streamable-http to run as a web service",
    )
    parser.add_argument("--host", default="0.0.0.0", help="Bind host for streamable-http")
    parser.add_argument("--port", type=int, default=8000, help="Port for streamable-http")
    args = parser.parse_args()

    if args.transport == "streamable-http":
        mcp.settings.host = args.host
        mcp.settings.port = args.port
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
