"""Render the leads.html output from FullLead objects."""
from __future__ import annotations
import json
from pathlib import Path
from collections import Counter
from jinja2 import Environment, FileSystemLoader, select_autoescape
from lib.types import FullLead
from lib.url_normalise import normalise_linkedin
from lib.templates._assets import LOGO_DATA_URI, RUBIK_FONT_DATA_URI

TEMPLATE_DIR = Path(__file__).parent / "templates"


def _to_view(full: FullLead) -> dict:
    el = full.enriched
    return {
        "key": normalise_linkedin(el.lead.linkedin_url),
        "name": el.lead.full_name,
        "position": el.lead.position,
        "company": el.lead.company,
        "linkedin_url": el.lead.linkedin_url,
        "sector": full.sector,
        "blurb": full.company_blurb,
        "signal": full.signal,
        "draft_message": full.draft_message,
        "signals": [
            {"title": s.title, "snippet": s.snippet, "url": s.url}
            for s in el.person_signals[:5]
        ],
    }


def render_html(leads: list[FullLead], output_path: Path) -> None:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    tpl = env.get_template("leads.html.j2")

    views = [_to_view(l) for l in leads]
    counts = Counter(l.signal for l in leads)
    sectors = sorted({l.sector for l in leads})

    html = tpl.render(
        leads=views,
        leads_json=json.dumps(views, ensure_ascii=False),
        counts={"STRONG": counts.get("STRONG", 0), "MEDIUM": counts.get("MEDIUM", 0), "THIN": counts.get("THIN", 0)},
        sectors=sectors,
        logo_data_uri=LOGO_DATA_URI,
        rubik_font_data_uri=RUBIK_FONT_DATA_URI,
    )
    output_path.write_text(html, encoding="utf-8")
