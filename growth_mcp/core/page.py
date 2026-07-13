"""Parse raw HTML into a structured Page model that checks operate on."""

from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.parse import urlparse

from selectolax.parser import HTMLParser


@dataclass
class Page:
    url: str
    status: int
    title: str | None
    meta_description: str | None
    canonical: str | None
    og_tags: dict[str, str]
    headings: list[tuple[int, str]]  # (level, text) in document order
    jsonld_blocks: list[dict]
    jsonld_errors: int
    text: str
    word_count: int
    images_total: int
    images_with_alt: int
    links_internal: int
    links_external: int
    has_noscript: bool
    spa_root_hint: bool  # bare #root/#app div — a sign content is JS-rendered


def parse_page(url: str, html: str, status: int = 200) -> Page:
    tree = HTMLParser(html)
    host = urlparse(url).hostname or ""

    title_node = tree.css_first("title")
    title = title_node.text(strip=True) if title_node else None

    meta_description = None
    for node in tree.css("meta[name]"):
        if (node.attributes.get("name") or "").lower() == "description":
            meta_description = (node.attributes.get("content") or "").strip() or None
            break

    canonical = None
    for node in tree.css("link[rel]"):
        if (node.attributes.get("rel") or "").lower() == "canonical":
            canonical = node.attributes.get("href")
            break

    og_tags: dict[str, str] = {}
    for node in tree.css("meta[property]"):
        prop = node.attributes.get("property") or ""
        if prop.startswith("og:"):
            og_tags[prop] = node.attributes.get("content") or ""

    headings = [
        (int(n.tag[1]), n.text(strip=True))
        for n in tree.css("h1, h2, h3, h4, h5, h6")
    ]

    jsonld_blocks: list[dict] = []
    jsonld_errors = 0
    for node in tree.css('script[type="application/ld+json"]'):
        try:
            data = json.loads(node.text())
        except (json.JSONDecodeError, TypeError):
            jsonld_errors += 1
            continue
        items = data if isinstance(data, list) else [data]
        jsonld_blocks.extend(i for i in items if isinstance(i, dict))

    imgs = tree.css("img")
    images_total = len(imgs)
    images_with_alt = sum(1 for i in imgs if (i.attributes.get("alt") or "").strip())

    links_internal = links_external = 0
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        if href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        link_host = urlparse(href).hostname
        if link_host is None or link_host == host:
            links_internal += 1
        else:
            links_external += 1

    has_noscript = tree.css_first("noscript") is not None
    spa_root_hint = tree.css_first("#root, #app, #__next, #___gatsby") is not None

    # Visible text: strip non-content tags, then collapse whitespace.
    for tag in ("script", "style", "noscript", "template"):
        for node in tree.css(tag):
            node.decompose()
    body = tree.css_first("body")
    raw_text = body.text(separator=" ") if body else tree.text(separator=" ")
    text = " ".join(raw_text.split())

    return Page(
        url=url,
        status=status,
        title=title,
        meta_description=meta_description,
        canonical=canonical,
        og_tags=og_tags,
        headings=headings,
        jsonld_blocks=jsonld_blocks,
        jsonld_errors=jsonld_errors,
        text=text,
        word_count=len(text.split()),
        images_total=images_total,
        images_with_alt=images_with_alt,
        links_internal=links_internal,
        links_external=links_external,
        has_noscript=has_noscript,
        spa_root_hint=spa_root_hint,
    )
