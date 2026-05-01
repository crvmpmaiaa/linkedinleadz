"""Central config: env loading, paths, constants."""
from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / ".env")

APOLLO_API_KEY = os.environ.get("APOLLO_API_KEY", "")
SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

XLSX_PATH = PROJECT_ROOT / "spencer_wstr_leads.xlsx"
CACHE_DIR = PROJECT_ROOT / "cache"
OUTPUT_HTML = PROJECT_ROOT / "leads.html"

CLAUDE_MODEL = "claude-sonnet-4-6"

# Domains we never want in the SerpAPI signal lists
EXCLUDED_DOMAINS = {
    "linkedin.com",
    "crunchbase.com",
    "zoominfo.com",
    "rocketreach.co",
    "bloomberg.com/profile",
}

# Consultancy proof points fed to the message writer
CONSULTANCY_SECTORS = {
    "pensions": "solving complex problems for pensions clients (member data, scheme administration, compliance workflows)",
    "insurance": "delivering practical AI work in the insurance space",
    "civil_engineering": "building apps that improve efficiency and time-keeping for civil engineering teams",
    "sign_language": "building solutions for the shortage of sign language interpreters",
}

# Pacing
APOLLO_PAUSE_S = 1.0
SERPAPI_PAUSE_S = 1.0
