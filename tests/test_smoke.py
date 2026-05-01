from pathlib import Path
from unittest.mock import patch
from lib.types import ApolloData, SearchResult


def test_smoke_end_to_end(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # Build a fake xlsx with 3 leads
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Priority Leads"
    ws.append(["First Name", "Last Name", "Position", "Company", "Email", "LinkedIn URL", "Status", "Notes"])
    ws.append(["Lee", "Werrell", "Owner", "Acme", None, "https://www.linkedin.com/in/x", "Not contacted", None])
    ws.append(["Amy", "Hall", "Director", "Beta", None, "https://www.linkedin.com/in/y", "Not contacted", None])
    ws.append(["Zoe", "Quin", "VP", "Gamma", None, "https://www.linkedin.com/in/z", "Not contacted", None])
    ws2 = wb.create_sheet("Message Template")
    for r in [
        "LINKEDIN MESSAGE TEMPLATE FOR SPENCER",
        "Template (personalise the [brackets] for each person):",
        "Hey [First Name], hope you're well.",
        "I've been doing work in [their sector].",
        "Cheers, Spencer",
        "PENSIONS/RETIREMENT: member data",
        "FINANCIAL SERVICES: KYC, regulatory reporting",
        "INSURANCE: claims",
        "TECHNOLOGY COMPANIES: dev workflows",
        "PROFESSIONAL SERVICES: document automation",
    ]:
        ws2.append([r])
    xlsx = tmp_path / "leads.xlsx"
    wb.save(xlsx)
    out = tmp_path / "out.html"

    # Mock all external calls
    with patch("lib.enricher.apollo_match") as ma, \
         patch("lib.enricher.serpapi_search") as ms, \
         patch("lib.enricher.time.sleep"), \
         patch("lib.classifier._claude_client") as cc, \
         patch("lib.message_writer._claude_client") as mc:
        ma.side_effect = [
            ApolloData(company_description="Strong co", company_domain="acme.com"),
            None,
            ApolloData(company_description="Med co", company_domain=None),
        ]
        ms.side_effect = [
            [SearchResult("T1", "useful informative snippet about Lee at Acme talking about AI", "https://e.com/1"),
             SearchResult("T2", "another useful snippet about Lee speaking at conference", "https://e.com/2")],
            [SearchResult("Tc", "company about", "https://acme.com/about")],
            [],
            [],
        ]
        from unittest.mock import MagicMock
        fake_classify = MagicMock()
        block = MagicMock(type="tool_use", input={"sector": "tech", "company_blurb": "Tech firm."})
        block.name = "classify_lead"
        fake_classify.content = [block]
        cc.return_value.messages.create.return_value = fake_classify

        fake_msg = MagicMock()
        fake_msg.content = [MagicMock(type="text", text="Hey, hope you're well…")]
        mc.return_value.messages.create.return_value = fake_msg

        from enrich_and_draft import main
        rc = main(["--xlsx", str(xlsx), "--out", str(out)])
        assert rc == 0

    assert out.exists()
    html = out.read_text()
    assert "Lee Werrell" in html
    assert "Amy Hall" in html
    assert "Zoe Quin" in html
