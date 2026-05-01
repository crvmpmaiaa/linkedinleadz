from pathlib import Path
import pytest
from lib.xlsx_reader import load_leads, load_template

FIXTURE = Path("tests/fixtures/sample_leads.xlsx")


def test_load_leads_returns_2_leads():
    leads = load_leads(FIXTURE)
    assert len(leads) == 2


def test_load_leads_first_row_fields():
    leads = load_leads(FIXTURE)
    lee = leads[0]
    assert lee.first_name == "Lee"
    assert lee.last_name == "Werrell"
    assert lee.position == "Owner"
    assert lee.company == "Compliance Consultant UK"
    assert lee.linkedin_url == "https://www.linkedin.com/in/leewerrell"
    assert lee.email is None


def test_load_leads_second_row_has_email():
    leads = load_leads(FIXTURE)
    assert leads[1].email == "amy@neo.example"


def test_load_template_success():
    tpl = load_template(FIXTURE)
    assert tpl.used_fallback is False
    assert "Hey [First Name]" in tpl.body
    assert "PENSIONS" in next(iter(tpl.sector_pain_points))


def test_load_template_has_5_sectors():
    tpl = load_template(FIXTURE)
    assert len(tpl.sector_pain_points) == 5


def test_load_template_pensions_pain_points():
    tpl = load_template(FIXTURE)
    pensions_key = next(k for k in tpl.sector_pain_points if "PENSIONS" in k)
    pp = tpl.sector_pain_points[pensions_key]
    assert any("member data" in p for p in pp)


def test_load_template_falls_back_when_sheet_missing(tmp_path: Path):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = "Priority Leads"
    wb.active.append(["First Name"])
    p = tmp_path / "broken.xlsx"
    wb.save(p)
    tpl = load_template(p)
    assert tpl.used_fallback is True
    assert "Hey" in tpl.body
    assert len(tpl.sector_pain_points) >= 5


def test_load_template_falls_back_when_too_few_sectors(tmp_path: Path):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = "Priority Leads"
    ws2 = wb.create_sheet("Message Template")
    for r in [
        "Template (personalise the [brackets] for each person):",
        "Hey [First Name]",
        "Cheers,",
        "Spencer",
        "PENSIONS/RETIREMENT: x",
        "FINANCIAL SERVICES: y",
    ]:
        ws2.append([r])
    p = tmp_path / "thin.xlsx"
    wb.save(p)
    tpl = load_template(p)
    assert tpl.used_fallback is True


def test_load_template_handles_multiline_body_cell(tmp_path: Path):
    """The real xlsx puts the whole template body in a single multi-line cell.
    Parser must split on '\\n' so the line-count check sees the actual lines."""
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = "Priority Leads"
    ws2 = wb.create_sheet("Message Template")
    body_cell = (
        "Hey [First Name], hope you're well.\n\n"
        "I've been doing work in [their sector].\n\n"
        "Given what you're doing at [Company], opportunities around [pain].\n\n"
        "Cheers, Spencer"
    )
    for r in [
        "Template (personalise the [brackets] for each person):",
        body_cell,
        "PENSIONS/RETIREMENT: x",
        "FINANCIAL SERVICES: y",
        "INSURANCE: z",
        "TECHNOLOGY COMPANIES: a",
        "PROFESSIONAL SERVICES: b",
    ]:
        ws2.append([r])
    p = tmp_path / "multiline.xlsx"
    wb.save(p)
    tpl = load_template(p)
    assert tpl.used_fallback is False
    assert "Hey [First Name]" in tpl.body
    assert len(tpl.sector_pain_points) == 5


def test_load_template_falls_back_when_body_too_short(tmp_path: Path):
    import openpyxl
    wb = openpyxl.Workbook()
    wb.active.title = "Priority Leads"
    ws2 = wb.create_sheet("Message Template")
    for r in [
        "Template (personalise the [brackets] for each person):",
        "Hey",
        "PENSIONS/RETIREMENT: x",
        "FINANCIAL SERVICES: y",
        "INSURANCE: z",
        "TECHNOLOGY COMPANIES: a",
        "PROFESSIONAL SERVICES: b",
    ]:
        ws2.append([r])
    p = tmp_path / "short.xlsx"
    wb.save(p)
    tpl = load_template(p)
    assert tpl.used_fallback is True
