from pathlib import Path
from lib.types import Lead, EnrichedLead, ApolloData, SearchResult, FullLead
from lib.renderer import render_html


def _full(signal="STRONG", sector="financial_services", name="Lee Werrell"):
    return FullLead(
        enriched=EnrichedLead(
            lead=Lead(
                first_name=name.split()[0], last_name=name.split()[-1],
                position="Owner", company="Acme",
                linkedin_url="https://www.linkedin.com/in/x",
            ),
            apollo=ApolloData(company_description="x"),
            person_signals=[SearchResult("T", "Snippet", "https://e.com")],
        ),
        sector=sector, company_blurb="A firm.", signal=signal,
        draft_message="Hey Lee, hope you're well.",
    )


def test_renders_all_leads(tmp_path: Path):
    out = tmp_path / "out.html"
    render_html([_full(), _full(name="Amy Hall", signal="MEDIUM")], out)
    html = out.read_text()
    assert "Lee Werrell" in html
    assert "Amy Hall" in html
    assert "STRONG" in html
    assert "MEDIUM" in html


def test_renders_signals_in_json_blob(tmp_path: Path):
    out = tmp_path / "out.html"
    render_html([_full()], out)
    html = out.read_text()
    assert "Hey Lee, hope you&#39;re well." in html or "Hey Lee, hope you're well." in html


def test_thin_lead_marker(tmp_path: Path):
    out = tmp_path / "out.html"
    render_html([_full(signal="THIN")], out)
    html = out.read_text()
    assert "THIN" in html


def test_count_summary(tmp_path: Path):
    out = tmp_path / "out.html"
    render_html([_full(), _full(signal="MEDIUM"), _full(signal="THIN")], out)
    html = out.read_text()
    assert "1 strong" in html
    assert "1 medium" in html
    assert "1 thin" in html
