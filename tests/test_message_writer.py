from pathlib import Path
from unittest.mock import patch, MagicMock
from lib.types import Lead, EnrichedLead, ApolloData, SearchResult, MessageTemplate
from lib.message_writer import build_prompt, write
from lib.cache import Cache


def _enriched() -> EnrichedLead:
    return EnrichedLead(
        lead=Lead(
            first_name="Lee", last_name="Werrell",
            position="Owner", company="Compliance Consultant UK",
            linkedin_url="x",
        ),
        apollo=ApolloData(company_description="Compliance firm"),
        person_signals=[SearchResult("t", "Lee spoke at IFGS 2026 about AI compliance", "https://e.com")],
    )


def _template() -> MessageTemplate:
    return MessageTemplate(
        body="Hey [First Name]...",
        sector_pain_points={
            "PENSIONS/RETIREMENT": ["member data"],
            "FINANCIAL SERVICES": ["KYC", "regulatory reporting"],
        },
    )


def test_prompt_includes_pain_points_for_matched_sector():
    p = build_prompt(_enriched(), "financial_services", "Compliance firm.", _template())
    assert "KYC" in p or "regulatory reporting" in p


def test_prompt_includes_proof_points_for_matched_sector():
    p = build_prompt(_enriched(), "pensions", "Pension firm.", _template())
    assert "pensions" in p.lower()


def test_prompt_for_other_sector_uses_breadth_proof():
    p = build_prompt(_enriched(), "other", "X.", _template())
    assert "civil engineering" in p.lower()
    assert "sign language" in p.lower()


def test_write_returns_message_text(tmp_path: Path):
    cache = Cache(tmp_path)
    fake = MagicMock()
    fake.content = [MagicMock(type="text", text="Hey Lee, hope you're well...")]
    with patch("lib.message_writer._claude_client") as mc:
        mc.return_value.messages.create.return_value = fake
        msg = write(_enriched(), "financial_services", "Compliance firm.", _template(), cache)
    assert msg.startswith("Hey Lee")


def test_write_falls_back_on_error(tmp_path: Path):
    cache = Cache(tmp_path)
    with patch("lib.message_writer._claude_client") as mc:
        mc.return_value.messages.create.side_effect = Exception("nope")
        msg = write(_enriched(), "other", "x.", _template(), cache)
    assert "[Draft generation failed]" in msg
