from lib.types import SearchResult
from lib.snippet_filter import is_substantive

COMPANY = "Neo Wealth"


def _r(snippet: str = "x" * 50, url: str = "https://example.com") -> SearchResult:
    return SearchResult(title="t", snippet=snippet, url=url)


def test_too_short_fails():
    assert not is_substantive(_r("short"), COMPANY)


def test_excluded_domain_fails():
    r = _r(snippet="A long enough snippet about something interesting" * 2,
           url="https://www.linkedin.com/in/x")
    assert not is_substantive(r, COMPANY)


def test_only_restates_company_fails():
    r = _r(snippet="Amy Hall is at Neo Wealth Neo Wealth Neo Wealth lots more")
    assert not is_substantive(r, COMPANY)


def test_substantive_passes():
    r = _r(snippet="Amy Hall spoke at IFGS 2026 about pension scheme administration challenges and AI",
           url="https://example.com/article")
    assert is_substantive(r, COMPANY)
