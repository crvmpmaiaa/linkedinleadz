"""Decide whether a SerpAPI result is 'substantive' enough to use as a signal."""
from __future__ import annotations
import re
from urllib.parse import urlparse
from lib.types import SearchResult
from lib.config import EXCLUDED_DOMAINS

STOP_WORDS = {
    "the", "and", "or", "for", "of", "to", "in", "on", "at", "a", "an",
    "is", "are", "was", "were", "be", "been", "being", "by", "with",
    "about", "from", "as", "that", "this", "it", "its", "his", "her",
}


def _host(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        return host
    except Exception:
        return ""


def _domain_excluded(url: str) -> bool:
    host = _host(url)
    return any(excluded in host for excluded in EXCLUDED_DOMAINS)


def _tokenise(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP_WORDS}


def is_substantive(result: SearchResult, company_name: str) -> bool:
    if len(result.snippet) < 40:
        return False
    if _domain_excluded(result.url):
        return False
    snippet_tokens = _tokenise(result.snippet)
    company_tokens = _tokenise(company_name)
    extra = snippet_tokens - company_tokens
    return len(extra) > len(company_tokens) * 2
