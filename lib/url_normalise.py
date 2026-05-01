"""Normalise a LinkedIn URL into a stable key for localStorage and dedup."""
from __future__ import annotations
from urllib.parse import urlparse


def normalise_linkedin(url: str) -> str:
    s = url.strip().lower()
    if "://" in s:
        s = s.split("://", 1)[1]
    if s.startswith("www."):
        s = s[4:]
    s = s.split("?", 1)[0].split("#", 1)[0]
    if s.endswith("/"):
        s = s[:-1]
    return s
