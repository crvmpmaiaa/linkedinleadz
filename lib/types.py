"""Shared dataclasses used across the pipeline."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal, Optional

SignalStrength = Literal["STRONG", "MEDIUM", "THIN"]
Sector = Literal[
    "pensions", "financial_services", "insurance",
    "tech", "professional_services", "other",
]


@dataclass
class Lead:
    first_name: str
    last_name: str
    position: str
    company: str
    linkedin_url: str
    email: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


@dataclass
class MessageTemplate:
    body: str
    sector_pain_points: dict[str, list[str]]
    used_fallback: bool = False


@dataclass
class SearchResult:
    title: str
    snippet: str
    url: str


@dataclass
class ApolloData:
    title: Optional[str] = None
    seniority: Optional[str] = None
    company_name: Optional[str] = None
    company_domain: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    headline: Optional[str] = None
    bio: Optional[str] = None
    linkedin_url: Optional[str] = None
    company_description: Optional[str] = None


@dataclass
class EnrichedLead:
    lead: Lead
    apollo: Optional[ApolloData] = None
    person_signals: list[SearchResult] = field(default_factory=list)
    company_signals: list[SearchResult] = field(default_factory=list)


@dataclass
class FullLead:
    """Everything needed to render one card in the HTML."""
    enriched: EnrichedLead
    sector: Sector
    company_blurb: str
    signal: SignalStrength
    draft_message: str
    error: Optional[str] = None  # set if the lead crashed during pipeline
