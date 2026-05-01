"""Load leads + parse the LinkedIn message template from spencer_wstr_leads.xlsx.

If the template sheet is missing or malformed, fall back to a hardcoded copy.
"""
from __future__ import annotations
import logging
from pathlib import Path
import openpyxl
from lib.types import Lead, MessageTemplate

log = logging.getLogger(__name__)


# Hardcoded fallback — last-resort copy of the template if the xlsx version breaks.
FALLBACK_BODY = """Hey [First Name], hope you're well.

I've been doing a lot of work recently helping companies in [their sector] figure out where AI can actually make a tangible difference to operations, not the hype stuff, the practical stuff.

Given what you're doing at [Company], I'd imagine there are some real opportunities around [specific pain point] that could save your team serious time.

Would you be open to a quick chat? No sales pitch, just curious to hear what's keeping you busy and whether there's anything we could help with.

Cheers,
Spencer"""

FALLBACK_SECTORS = {
    "PENSIONS/RETIREMENT": [
        "member data management", "compliance automation",
        "scheme administration", "trustee reporting",
    ],
    "FINANCIAL SERVICES": [
        "KYC/AML processes", "client onboarding",
        "regulatory reporting", "fraud detection",
    ],
    "INSURANCE": [
        "claims processing", "underwriting automation",
        "policy administration", "customer comms",
    ],
    "TECHNOLOGY COMPANIES": [
        "development workflows", "testing automation",
        "deployment pipelines", "data ops",
    ],
    "PROFESSIONAL SERVICES": [
        "document automation", "client reporting",
        "resource allocation", "billing",
    ],
}

EXPECTED_SECTOR_HEADERS = list(FALLBACK_SECTORS.keys())
TEMPLATE_MARKER = "Template (personalise the [brackets] for each person):"


def load_leads(xlsx_path: Path) -> list[Lead]:
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["Priority Leads"]
    leads: list[Lead] = []
    rows = list(ws.iter_rows(values_only=True))
    for row in rows[1:]:  # skip header
        if not row or not row[0]:
            continue
        leads.append(Lead(
            first_name=str(row[0]).strip() if row[0] else "",
            last_name=str(row[1]).strip() if row[1] else "",
            position=str(row[2]).strip() if row[2] else "",
            company=str(row[3]).strip() if row[3] else "",
            email=str(row[4]).strip() if row[4] else None,
            linkedin_url=str(row[5]).strip() if row[5] else "",
            status=str(row[6]).strip() if row[6] else None,
            notes=str(row[7]).strip() if row[7] else None,
        ))
    return leads


def _fallback() -> MessageTemplate:
    return MessageTemplate(
        body=FALLBACK_BODY,
        sector_pain_points={k: list(v) for k, v in FALLBACK_SECTORS.items()},
        used_fallback=True,
    )


def load_template(xlsx_path: Path) -> MessageTemplate:
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    if "Message Template" not in wb.sheetnames:
        log.warning("template parse failure: 'Message Template' sheet missing — using fallback")
        return _fallback()

    ws = wb["Message Template"]
    rows = [r[0] for r in ws.iter_rows(values_only=True)]
    rows = [str(r).strip() if r else None for r in rows]

    # Locate the template-body marker
    try:
        marker_idx = next(i for i, r in enumerate(rows) if r and TEMPLATE_MARKER in r)
    except StopIteration:
        log.warning("template parse failure: marker line missing — using fallback")
        return _fallback()

    # Body = rows after marker, until we hit a sector header or "PERSONALISATION TIPS" line.
    # A single cell may contain multiple lines separated by '\n' (Spencer authored the
    # template body as one multi-line cell), so we expand each cell into its component lines.
    body_lines: list[str] = []
    sector_start = len(rows)
    for i in range(marker_idx + 1, len(rows)):
        r = rows[i]
        if r is None:
            body_lines.append("")
            continue
        if any(r.startswith(h) for h in EXPECTED_SECTOR_HEADERS):
            sector_start = i
            break
        if "PERSONALISATION TIPS" in r:
            sector_start = i + 1
            continue
        body_lines.extend(r.split("\n"))

    body = "\n".join(body_lines).strip()
    if len([l for l in body_lines if l.strip()]) < 3:
        log.warning("template parse failure: body has fewer than 3 non-empty lines — using fallback")
        return _fallback()

    # Parse sectors
    sectors: dict[str, list[str]] = {}
    for r in rows[sector_start:]:
        if not r:
            continue
        for header in EXPECTED_SECTOR_HEADERS:
            if r.startswith(header) and ":" in r:
                _, _, tail = r.partition(":")
                pps = [p.strip() for p in tail.split(",") if p.strip()]
                if pps:
                    sectors[header] = pps

    if len(sectors) < 3:
        log.warning("template parse failure: fewer than 3 sector headers found — using fallback")
        return _fallback()

    return MessageTemplate(body=body, sector_pain_points=sectors, used_fallback=False)
