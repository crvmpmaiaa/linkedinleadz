"""WSTR Lead Engine — enrichment & personalisation pipeline.

Usage:
  python enrich_and_draft.py [--no-cache [STAGE ...]] [--limit N] [--xlsx PATH] [--out PATH]

Reads spencer_wstr_leads.xlsx, enriches each lead via Apollo + SerpAPI,
classifies sector + writes a personalised LinkedIn draft via Claude,
and renders leads.html.
"""
from __future__ import annotations
import argparse
import logging
import sys
from pathlib import Path

from lib.config import XLSX_PATH, CACHE_DIR, OUTPUT_HTML
from lib.cache import Cache
from lib.xlsx_reader import load_leads, load_template
from lib.enricher import enrich
from lib.classifier import classify
from lib.signal_score import score
from lib.message_writer import write as write_message
from lib.renderer import render_html
from lib.types import FullLead

VALID_STAGES = {"apollo", "serpapi", "classifier", "message_writer"}


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--no-cache", nargs="*", default=None,
                   help="Disable cache reads. With no value: all stages. With values: only those stages.")
    p.add_argument("--limit", type=int, default=None, help="Process only the first N leads.")
    p.add_argument("--xlsx", type=Path, default=XLSX_PATH)
    p.add_argument("--out", type=Path, default=OUTPUT_HTML)
    return p.parse_args(argv)


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def build_cache(args: argparse.Namespace) -> Cache:
    if args.no_cache is None:
        return Cache(CACHE_DIR)
    if len(args.no_cache) == 0:
        return Cache(CACHE_DIR, no_cache_all=True)
    invalid = set(args.no_cache) - VALID_STAGES
    if invalid:
        sys.exit(f"Unknown stage(s) for --no-cache: {invalid}. Valid: {VALID_STAGES}")
    return Cache(CACHE_DIR, no_cache_stages=set(args.no_cache))


def process_one(lead, cache: Cache, template) -> FullLead:
    enriched = enrich(lead, cache)
    sector, blurb = classify(enriched, cache)
    signal = score(enriched)
    msg = write_message(enriched, sector, blurb, template, cache)
    return FullLead(
        enriched=enriched, sector=sector, company_blurb=blurb,
        signal=signal, draft_message=msg,
    )


def main(argv: list[str]) -> int:
    configure_logging()
    log = logging.getLogger("enrich_and_draft")
    args = parse_args(argv)
    cache = build_cache(args)

    log.info("Loading leads from %s", args.xlsx)
    leads = load_leads(args.xlsx)
    template = load_template(args.xlsx)
    if template.used_fallback:
        log.warning("Using fallback message template (xlsx parse failed)")

    if args.limit:
        leads = leads[:args.limit]

    log.info("Processing %d leads…", len(leads))

    full: list[FullLead] = []
    for i, lead in enumerate(leads, start=1):
        log.info("[%d/%d] %s — %s", i, len(leads), lead.full_name, lead.company)
        try:
            full.append(process_one(lead, cache, template))
        except Exception as e:
            log.exception("Lead %d crashed: %s", i, e)
            from lib.types import EnrichedLead
            full.append(FullLead(
                enriched=EnrichedLead(lead=lead),
                sector="other", company_blurb="",
                signal="THIN",
                draft_message="[Lead processing crashed — see logs]",
                error=str(e),
            ))

    log.info("Rendering HTML to %s", args.out)
    render_html(full, args.out)
    log.info("Done. Open file://%s in your browser.", args.out.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
