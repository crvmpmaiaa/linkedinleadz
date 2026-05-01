"""Apollo people/match wrapper. Returns ApolloData or None."""
from __future__ import annotations
import logging
from typing import Optional
import requests
from lib.types import ApolloData
from lib.cache import Cache
from lib.config import APOLLO_API_KEY

log = logging.getLogger(__name__)
URL = "https://api.apollo.io/api/v1/people/match"


def _fetch(linkedin_url: str) -> Optional[dict]:
    try:
        resp = requests.post(
            URL,
            headers={
                "Cache-Control": "no-cache",
                "Content-Type": "application/json",
                "X-Api-Key": APOLLO_API_KEY,
            },
            params={"linkedin_url": linkedin_url},
            timeout=15,
        )
        if resp.status_code != 200:
            log.warning("apollo non-200 for %s: %s", linkedin_url, resp.status_code)
            return None
        return resp.json()
    except requests.RequestException as e:
        log.warning("apollo network error for %s: %s", linkedin_url, e)
        return None


def _normalise(payload: dict) -> Optional[ApolloData]:
    person = payload.get("person") if isinstance(payload, dict) else None
    if not person:
        return None
    org = person.get("organization") or {}
    return ApolloData(
        title=person.get("title"),
        seniority=person.get("seniority"),
        headline=person.get("headline"),
        linkedin_url=person.get("linkedin_url"),
        bio=person.get("functions") and ", ".join(person["functions"]) or None,
        company_name=org.get("name"),
        company_domain=org.get("primary_domain"),
        company_size=str(org.get("estimated_num_employees", "")) or None,
        industry=org.get("industry"),
        company_description=org.get("short_description"),
    )


def match(linkedin_url: str, cache: Cache) -> Optional[ApolloData]:
    payload = cache.get_or_fetch(
        "apollo",
        {"linkedin_url": linkedin_url},
        lambda: _fetch(linkedin_url) or {},
    )
    return _normalise(payload) if payload else None
