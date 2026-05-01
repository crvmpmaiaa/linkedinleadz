from lib.types import (
    Lead, EnrichedLead, ApolloData, SearchResult,
)
from lib.signal_score import score


def _lead() -> Lead:
    return Lead(
        first_name="X", last_name="Y", position="P",
        company="Acme", linkedin_url="x",
    )


def _good_signal(n: int = 3) -> list[SearchResult]:
    return [
        SearchResult(
            title=f"Article {i}",
            snippet=f"Article {i} discusses many interesting industry topics about ML " * 2,
            url=f"https://example.com/{i}",
        )
        for i in range(n)
    ]


def test_strong_when_apollo_desc_and_two_substantive():
    el = EnrichedLead(
        lead=_lead(),
        apollo=ApolloData(company_description="Acme makes widgets"),
        person_signals=_good_signal(2),
    )
    assert score(el) == "STRONG"


def test_medium_when_only_apollo():
    el = EnrichedLead(
        lead=_lead(),
        apollo=ApolloData(company_description="Acme makes widgets"),
        person_signals=[],
    )
    assert score(el) == "MEDIUM"


def test_medium_when_only_signals():
    el = EnrichedLead(
        lead=_lead(),
        apollo=None,
        person_signals=_good_signal(2),
    )
    assert score(el) == "MEDIUM"


def test_thin_when_neither():
    el = EnrichedLead(lead=_lead(), apollo=None, person_signals=[])
    assert score(el) == "THIN"


def test_thin_when_apollo_desc_empty():
    el = EnrichedLead(
        lead=_lead(),
        apollo=ApolloData(company_description=""),
        person_signals=[],
    )
    assert score(el) == "THIN"


def test_one_substantive_signal_does_not_trigger_strong():
    el = EnrichedLead(
        lead=_lead(),
        apollo=ApolloData(company_description="Acme makes widgets"),
        person_signals=_good_signal(1),
    )
    assert score(el) == "MEDIUM"
