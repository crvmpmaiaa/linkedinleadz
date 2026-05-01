"""SerpAPI Google search wrapper."""
from __future__ import annotations
import logging
from urllib.parse import urlparse
import requests
from lib.types import SearchResult
from lib.cache import Cache
from lib.config import SERPAPI_KEY, EXCLUDED_DOMAINS

log = logging.getLogger(__name__)
URL = "https://serpapi.com/search.json"


def _host(url: str) -> str:
    try:
        host = urlparse(url).netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        return host
    except Exception:
        return ""


def _is_excluded(url: str) -> bool:
    host = _host(url)
    return any(d in host for d in EXCLUDED_DOMAINS)


def _fetch(query: str, num: int) -> dict:
    try:
        resp = requests.get(
            URL,
            params={
                "engine": "google",
                "q": query,
                "num": num,
                "api_key": SERPAPI_KEY,
            },
            timeout=20,
        )
        if resp.status_code != 200:
            log.warning("serpapi non-200 for %r: %s", query, resp.status_code)
            return {}
        return resp.json()
    except requests.RequestException as e:
        log.warning("serpapi network error for %r: %s", query, e)
        return {}


def search(query: str, cache: Cache, num: int = 5) -> list[SearchResult]:
    payload = cache.get_or_fetch(
        "serpapi",
        {"q": query, "num": num},
        lambda: _fetch(query, num),
    )
    organic = payload.get("organic_results", []) if isinstance(payload, dict) else []
    out: list[SearchResult] = []
    for r in organic:
        url = r.get("link", "")
        if _is_excluded(url):
            continue
        out.append(SearchResult(
            title=r.get("title", ""),
            snippet=r.get("snippet", ""),
            url=url,
        ))
    return out
