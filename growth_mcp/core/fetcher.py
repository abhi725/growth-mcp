"""Safe HTTP fetching: SSRF guard, robots-friendly UA, size/redirect limits, TTL cache."""

from __future__ import annotations

import ipaddress
import socket
import time
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

import httpx

USER_AGENT = "growth-mcp/0.1 (+https://github.com/abhi725/growth-mcp)"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB response cap
MAX_REDIRECTS = 5
TIMEOUT = 15.0
CACHE_TTL = 300.0  # seconds

_cache: dict[str, tuple[float, "FetchResult"]] = {}


class FetchError(Exception):
    """Raised when a URL is unsafe or malformed. Callers of fetch() never see it."""


@dataclass
class FetchResult:
    requested_url: str
    final_url: str
    status: int
    text: str
    ok: bool
    error: str | None = None


def _host_is_public(host: str) -> bool:
    """Resolve *host* and reject private/loopback/link-local/reserved IPs (SSRF guard)."""
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise FetchError(f"Could not resolve host: {host}")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            return False
    return True


def _validate_url(url: str) -> None:
    """Raise FetchError unless *url* is a public http(s) address."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise FetchError(f"Unsupported scheme '{parsed.scheme or '(none)'}' — only http/https")
    if not parsed.hostname:
        raise FetchError("URL has no hostname")
    if not _host_is_public(parsed.hostname):
        raise FetchError(f"Refusing to fetch non-public address: {parsed.hostname}")


async def fetch(url: str, *, use_cache: bool = True) -> FetchResult:
    """Fetch a URL safely. Never raises — failures come back in FetchResult.error."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    now = time.monotonic()
    if use_cache and url in _cache:
        ts, cached = _cache[url]
        if now - ts < CACHE_TTL:
            return cached
    result = await _fetch_no_cache(url)
    if result.ok:
        _cache[url] = (now, result)
    return result


async def _fetch_no_cache(url: str) -> FetchResult:
    requested = url
    try:
        async with httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT,
            follow_redirects=False,  # redirects are followed manually so every hop is SSRF-checked
        ) as client:
            for _ in range(MAX_REDIRECTS + 1):
                _validate_url(url)
                async with client.stream("GET", url) as resp:
                    if resp.is_redirect:
                        location = resp.headers.get("location")
                        if not location:
                            return FetchResult(
                                requested, url, resp.status_code, "", False,
                                "Redirect without Location header",
                            )
                        url = urljoin(url, location)
                        continue
                    chunks: list[bytes] = []
                    size = 0
                    async for chunk in resp.aiter_bytes():
                        size += len(chunk)
                        if size > MAX_BYTES:
                            return FetchResult(
                                requested, url, resp.status_code, "", False,
                                f"Response larger than {MAX_BYTES // (1024 * 1024)}MB limit",
                            )
                        chunks.append(chunk)
                    text = b"".join(chunks).decode(resp.encoding or "utf-8", errors="replace")
                    return FetchResult(requested, str(resp.url), resp.status_code, text, resp.is_success)
            return FetchResult(requested, url, 0, "", False, f"Too many redirects (>{MAX_REDIRECTS})")
    except FetchError as e:
        return FetchResult(requested, url, 0, "", False, str(e))
    except httpx.HTTPError as e:
        return FetchResult(requested, url, 0, "", False, f"{type(e).__name__}: {e}")
