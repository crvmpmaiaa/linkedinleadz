"""Score an EnrichedLead as STRONG/MEDIUM/THIN."""
from __future__ import annotations
from lib.types import EnrichedLead, SignalStrength
from lib.snippet_filter import is_substantive


def score(enriched: EnrichedLead) -> SignalStrength:
    has_apollo_desc = bool(
        enriched.apollo and enriched.apollo.company_description and enriched.apollo.company_description.strip()
    )
    company_name = enriched.lead.company or ""
    substantive_count = sum(
        1 for s in enriched.person_signals if is_substantive(s, company_name)
    )
    has_signals = substantive_count >= 2

    if has_apollo_desc and has_signals:
        return "STRONG"
    if has_apollo_desc or has_signals:
        return "MEDIUM"
    return "THIN"
