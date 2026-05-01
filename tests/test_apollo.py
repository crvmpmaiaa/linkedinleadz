import json
from pathlib import Path
import responses
from lib.apollo import match
from lib.cache import Cache


@responses.activate
def test_match_happy_path(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.POST,
        "https://api.apollo.io/api/v1/people/match",
        json={"person": {
            "title": "Owner",
            "seniority": "owner",
            "headline": "Compliance expert",
            "linkedin_url": "https://www.linkedin.com/in/leewerrell",
            "organization": {
                "name": "Compliance Consultant UK",
                "primary_domain": "complianceconsultant.co.uk",
                "estimated_num_employees": 5,
                "industry": "financial services",
                "short_description": "Compliance consulting firm",
            },
        }},
        status=200,
    )

    data = match("https://www.linkedin.com/in/leewerrell", cache)
    assert data is not None
    assert data.title == "Owner"
    assert data.company_name == "Compliance Consultant UK"
    assert data.company_domain == "complianceconsultant.co.uk"
    assert data.company_description == "Compliance consulting firm"


@responses.activate
def test_match_404_returns_none(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.POST,
        "https://api.apollo.io/api/v1/people/match",
        status=404,
    )
    assert match("https://www.linkedin.com/in/nobody", cache) is None


@responses.activate
def test_match_uses_cache_on_second_call(tmp_path: Path):
    cache = Cache(tmp_path)
    responses.add(
        responses.POST,
        "https://api.apollo.io/api/v1/people/match",
        json={"person": {"title": "X", "linkedin_url": "u"}},
        status=200,
    )
    match("https://linkedin.com/in/x", cache)
    match("https://linkedin.com/in/x", cache)
    assert len(responses.calls) == 1
