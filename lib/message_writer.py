"""LinkedIn DM draft writer via Claude."""
from __future__ import annotations
import logging
from typing import Optional
import anthropic
from lib.types import EnrichedLead, MessageTemplate, Sector
from lib.cache import Cache
from lib.config import ANTHROPIC_API_KEY, CLAUDE_MODEL, CONSULTANCY_SECTORS

log = logging.getLogger(__name__)

_CLIENT: Optional[anthropic.Anthropic] = None


def _claude_client() -> anthropic.Anthropic:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _CLIENT


# Map our internal sector enum to the template's sector header
SECTOR_HEADER_MAP = {
    "pensions": "PENSIONS/RETIREMENT",
    "financial_services": "FINANCIAL SERVICES",
    "insurance": "INSURANCE",
    "tech": "TECHNOLOGY COMPANIES",
    "professional_services": "PROFESSIONAL SERVICES",
    "other": None,
}


def _proof_block(sector: Sector) -> str:
    if sector == "pensions":
        return f"You are already {CONSULTANCY_SECTORS['pensions']}, so reference that as proof."
    if sector == "insurance":
        return f"You are already {CONSULTANCY_SECTORS['insurance']}, so reference that as proof."
    return (
        "Use the breadth of recent work as proof: "
        f"{CONSULTANCY_SECTORS['civil_engineering']}, and "
        f"{CONSULTANCY_SECTORS['sign_language']}."
    )


def _pain_points(sector: Sector, template: MessageTemplate) -> list[str]:
    header = SECTOR_HEADER_MAP.get(sector)
    if header and header in template.sector_pain_points:
        return template.sector_pain_points[header]
    # Flatten everything when "other"
    out: list[str] = []
    for v in template.sector_pain_points.values():
        out.extend(v)
    return out[:4]


PROMPT = """You are drafting a LinkedIn direct message in Spencer's voice for cold outreach to a new prospect.

The voice is "no sales pitch, just curious". Five-beat structure:
1. Greeting using first name
2. What Spencer does (helping companies in their sector with practical AI, not hype)
3. Company-specific opportunity using a sector pain point
4. Ask for a quick chat
5. Sign off with "Cheers, Spencer"

Keep it under 120 words. Plain text only. No markdown, no bullet points. No subject line — this is a LinkedIn DM. Do not invent client names or stats. Match the tone "no sales pitch, just curious".

PROOF POINTS (pick whichever fits, do NOT name specific clients):
{proof}

LEAD:
- Name: {first_name}
- Position: {position}
- Company: {company}
- Sector: {sector}

CONTEXT:
- Company blurb: {blurb}
- Public signals about this person:
{signals}

SECTOR PAIN POINTS (pick one and weave it in naturally):
{pain_points}

Reference voice (the original template — match its tone, do NOT copy verbatim):
---
{template_body}
---

Output the DM body and nothing else."""


def build_prompt(
    enriched: EnrichedLead,
    sector: Sector,
    blurb: str,
    template: MessageTemplate,
) -> str:
    pp = _pain_points(sector, template)
    sigs = "\n".join(f"  - {s.title}: {s.snippet}" for s in enriched.person_signals[:3]) or "  (none)"
    return PROMPT.format(
        proof=_proof_block(sector),
        first_name=enriched.lead.first_name,
        position=enriched.lead.position,
        company=enriched.lead.company,
        sector=sector,
        blurb=blurb or "(none)",
        signals=sigs,
        pain_points="\n".join(f"  - {p}" for p in pp),
        template_body=template.body,
    )


def _call_claude(prompt: str) -> str:
    resp = _claude_client().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    parts = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
    return "\n".join(parts).strip()


def write(
    enriched: EnrichedLead,
    sector: Sector,
    blurb: str,
    template: MessageTemplate,
    cache: Cache,
) -> str:
    prompt = build_prompt(enriched, sector, blurb, template)

    def _fetch():
        try:
            return {"text": _call_claude(prompt)}
        except Exception as e:
            log.warning("message_writer error for %s: %s", enriched.lead.full_name, e)
            return {"text": "[Draft generation failed] - please review and write manually"}

    payload = cache.get_or_fetch(
        "message_writer",
        {"prompt": prompt, "model": CLAUDE_MODEL},
        _fetch,
    )
    return payload.get("text", "[Draft generation failed]")
