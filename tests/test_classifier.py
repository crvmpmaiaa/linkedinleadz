from pathlib import Path
from unittest.mock import patch, MagicMock
from lib.types import Lead, EnrichedLead, ApolloData, SearchResult
from lib.classifier import classify
from lib.cache import Cache


def _enriched(industry: str = "pensions") -> EnrichedLead:
    return EnrichedLead(
        lead=Lead(
            first_name="A", last_name="B", position="CTO",
            company="Heywood", linkedin_url="x",
        ),
        apollo=ApolloData(
            industry=industry,
            company_description="Pension administration software vendor",
        ),
        person_signals=[SearchResult("t", "talked about pensions tech", "https://example.com")],
    )


def test_classify_returns_sector_and_blurb(tmp_path: Path):
    cache = Cache(tmp_path)
    fake_response = MagicMock()
    block = MagicMock(
        type="tool_use",
        input={"sector": "pensions", "company_blurb": "Pension software firm."},
    )
    block.name = "classify_lead"
    fake_response.content = [block]
    fake_response.stop_reason = "tool_use"

    with patch("lib.classifier._claude_client") as mc:
        mc.return_value.messages.create.return_value = fake_response
        sector, blurb = classify(_enriched(), cache)

    assert sector == "pensions"
    assert blurb == "Pension software firm."


def test_classify_falls_back_on_error(tmp_path: Path):
    cache = Cache(tmp_path)
    with patch("lib.classifier._claude_client") as mc:
        mc.return_value.messages.create.side_effect = Exception("boom")
        sector, blurb = classify(_enriched(), cache)
    assert sector == "other"
    assert blurb == ""
