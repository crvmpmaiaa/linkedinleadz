from pathlib import Path
from unittest.mock import patch
from lib.types import Lead, ApolloData, SearchResult
from lib.enricher import enrich
from lib.cache import Cache


def _lead() -> Lead:
    return Lead(
        first_name="Lee", last_name="Werrell",
        position="Owner", company="Compliance Consultant UK",
        linkedin_url="https://www.linkedin.com/in/leewerrell",
    )


def test_enrich_calls_apollo_and_two_serpapi_searches_when_domain_known(tmp_path: Path):
    cache = Cache(tmp_path)
    with patch("lib.enricher.apollo_match") as ma, \
         patch("lib.enricher.serpapi_search") as ms, \
         patch("lib.enricher.time.sleep"):
        ma.return_value = ApolloData(
            company_name="Compliance Consultant UK",
            company_domain="cc.co.uk",
            company_description="Compliance firm",
        )
        ms.side_effect = [
            [SearchResult("p", "person snippet", "https://example.com/p")],
            [SearchResult("c", "company snippet", "https://cc.co.uk")],
        ]

        result = enrich(_lead(), cache)

        assert ma.call_count == 1
        assert ms.call_count == 2
        assert len(result.person_signals) == 1
        assert len(result.company_signals) == 1


def test_enrich_skips_company_search_when_no_domain(tmp_path: Path):
    cache = Cache(tmp_path)
    with patch("lib.enricher.apollo_match") as ma, \
         patch("lib.enricher.serpapi_search") as ms, \
         patch("lib.enricher.time.sleep"):
        ma.return_value = None
        ms.return_value = []
        result = enrich(_lead(), cache)
        assert ms.call_count == 1  # only person search
        assert result.apollo is None
        assert result.company_signals == []
