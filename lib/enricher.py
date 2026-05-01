"""Per-lead enrichment: Apollo match + 1-2 SerpAPI searches."""
from __future__ import annotations
import time
from lib.types import Lead, EnrichedLead
from lib.cache import Cache
from lib.apollo import match as apollo_match
from lib.serpapi import search as serpapi_search
from lib.config import APOLLO_PAUSE_S, SERPAPI_PAUSE_S


def enrich(lead: Lead, cache: Cache) -> EnrichedLead:
    apollo_data = apollo_match(lead.linkedin_url, cache)
    time.sleep(APOLLO_PAUSE_S)

    person_query = f'"{lead.first_name} {lead.last_name}" "{lead.company}"'
    person_signals = serpapi_search(person_query, cache, num=5)
    time.sleep(SERPAPI_PAUSE_S)

    company_signals = []
    domain = apollo_data.company_domain if apollo_data else None
    if domain:
        company_signals = serpapi_search(f"site:{domain}", cache, num=5)
        time.sleep(SERPAPI_PAUSE_S)

    return EnrichedLead(
        lead=lead,
        apollo=apollo_data,
        person_signals=person_signals,
        company_signals=company_signals,
    )
