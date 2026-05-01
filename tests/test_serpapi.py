from pathlib import Path
import responses
from lib.serpapi import search
from lib.cache import Cache


@responses.activate
def test_search_returns_results(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.GET,
        "https://serpapi.com/search.json",
        json={"organic_results": [
            {"title": "T1", "snippet": "S1 about something useful", "link": "https://example.com/a"},
            {"title": "T2", "snippet": "S2 also useful", "link": "https://example.com/b"},
        ]},
        status=200,
    )
    results = search('"Lee Werrell" "Compliance Consultant UK"', cache)
    assert len(results) == 2
    assert results[0].title == "T1"
    assert results[0].url == "https://example.com/a"


@responses.activate
def test_search_filters_excluded_domains(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.GET,
        "https://serpapi.com/search.json",
        json={"organic_results": [
            {"title": "T1", "snippet": "S1", "link": "https://www.linkedin.com/in/x"},
            {"title": "T2", "snippet": "S2", "link": "https://example.com/keep"},
            {"title": "T3", "snippet": "S3", "link": "https://crunchbase.com/person/y"},
        ]},
        status=200,
    )
    results = search("q", cache)
    urls = [r.url for r in results]
    assert urls == ["https://example.com/keep"]


@responses.activate
def test_search_handles_no_results(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.GET,
        "https://serpapi.com/search.json",
        json={},
        status=200,
    )
    assert search("q", cache) == []


@responses.activate
def test_search_handles_non_200(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.GET,
        "https://serpapi.com/search.json",
        status=500,
    )
    assert search("q", cache) == []
