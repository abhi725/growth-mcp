# Example conversations

Once growth-mcp is connected to your MCP client, just talk naturally. The AI decides
which tools to call.

## AI-readiness audit

> **You:** Is my website ready for AI search? Check https://example.com

The assistant calls `audit_ai_readiness` and narrates the score, what passed,
what failed, and the fix list — with evidence for each finding.

## Competitor comparison

> **You:** Compare example.com with rival.com for AI visibility

Calls `compare_ai_readiness` — you get a scoreboard, the winner, exactly which
checks differ, and the top fixes to close the gap.

## Focused checks

> **You:** Does my robots.txt block AI crawlers like GPTBot?

The `ai_crawler_access` finding inside `audit_ai_readiness` answers this — a
surprisingly common reason sites never appear in AI answers.

> **You:** Validate the llms.txt on example.com

Calls `check_llms_txt` — reports presence, format validity, sections, links,
and concrete issues per the llmstxt.org spec.

> **You:** Run an on-page SEO audit of https://example.com/pricing

Calls `audit_onpage_seo` — title/meta lengths, H1s, canonical, Open Graph,
image alt coverage, link counts, and an issues list.

## Using the built-in prompts

Clients that support MCP prompts expose these as slash-commands:

- `full_site_audit` — complete audit with prioritized, effort-estimated fixes
- `compare_with_competitor` — punchy side-by-side comparison
