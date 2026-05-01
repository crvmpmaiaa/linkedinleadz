"""Sector classifier via Claude tool use."""
from __future__ import annotations
import json
import logging
from typing import Optional
import anthropic
from lib.types import EnrichedLead, Sector
from lib.cache import Cache
from lib.config import ANTHROPIC_API_KEY, CLAUDE_MODEL

log = logging.getLogger(__name__)

_CLIENT: Optional[anthropic.Anthropic] = None


def _claude_client() -> anthropic.Anthropic:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _CLIENT


TOOL = {
    "name": "classify_lead",
    "description": "Classify a lead's sector and produce a one-sentence company blurb.",
    "input_schema": {
        "type": "object",
        "properties": {
            "sector": {
                "type": "string",
                "enum": [
                    "pensions", "financial_services", "insurance",
                    "tech", "professional_services", "other",
                ],
            },
            "company_blurb": {
                "type": "string",
                "description": "One sentence describing what the company does, in plain English.",
            },
        },
        "required": ["sector", "company_blurb"],
    },
}

PROMPT = """Classify this lead.

Lead:
- Name: {full_name}
- Position: {position}
- Company: {company}
- Apollo industry: {industry}
- Apollo company description: {company_description}
- Top public mentions:
{signals}

Pick the best-fitting sector from the enum and write one neutral sentence describing the company. Use the classify_lead tool to respond."""


def _build_prompt(enriched: EnrichedLead) -> str:
    a = enriched.apollo
    sigs = "\n".join(
        f"  - {s.title}: {s.snippet}" for s in enriched.person_signals[:3]
    ) or "  (none)"
    return PROMPT.format(
        full_name=enriched.lead.full_name,
        position=enriched.lead.position,
        company=enriched.lead.company,
        industry=(a.industry if a else "") or "(unknown)",
        company_description=(a.company_description if a else "") or "(unknown)",
        signals=sigs,
    )


def _call_claude(prompt: str) -> tuple[Sector, str]:
    resp = _claude_client().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=300,
        tools=[TOOL],
        tool_choice={"type": "tool", "name": "classify_lead"},
        messages=[{"role": "user", "content": prompt}],
    )
    for block in resp.content:
        if getattr(block, "type", None) == "tool_use" and block.name == "classify_lead":
            data = block.input
            return data["sector"], data["company_blurb"]
    return "other", ""


def classify(enriched: EnrichedLead, cache: Cache) -> tuple[Sector, str]:
    prompt = _build_prompt(enriched)

    def _fetch():
        try:
            sector, blurb = _call_claude(prompt)
            return {"sector": sector, "company_blurb": blurb}
        except Exception as e:
            log.warning("classifier error for %s: %s", enriched.lead.full_name, e)
            return {"sector": "other", "company_blurb": ""}

    payload = cache.get_or_fetch(
        "classifier",
        {"prompt": prompt, "model": CLAUDE_MODEL},
        _fetch,
    )
    return payload.get("sector", "other"), payload.get("company_blurb", "")
