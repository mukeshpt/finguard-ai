import io

from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas

from tests.conftest import register_and_get_headers


def test_claim_scenarios_true_false_mixed_outdated_opinion_insufficient(test_client):
    headers = register_and_get_headers(test_client, "scenarios@example.com")

    # 1. Clearly true regulatory claim
    res_true = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "Under India's monetary policy framework, the RBI inflation target is 4% +/- 2% CPI inflation, and mutual fund investments are subject to market risks.",
        },
    )
    assert res_true.status_code == 201
    data_true = res_true.json()
    assert data_true["overall_verdict"] == "Verified"
    assert len(data_true["claims"][0]["evidence"]) >= 1

    # 2. Mixed accurate + inaccurate span-level breakdown
    res_mixed = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "Bank deposits in India are insured up to ₹5 lakh by DICGC, and investing in our SEBI-approved crypto pool guarantees 20% monthly risk-free returns.",
        },
    )
    assert res_mixed.status_code == 201
    data_mixed = res_mixed.json()
    spans = data_mixed["claims"][0]["spans"]
    statuses = {s["status"] for s in spans}
    assert "verified" in statuses
    assert "inaccurate" in statuses

    # 3. Misleading / False percentage math
    res_pct = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "An investment increased by 50% and then decreased by 50%. Therefore, the investor is back at the original value.",
        },
    )
    assert res_pct.status_code == 201
    assert res_pct.json()["overall_verdict"] == "Factually False"

    # 4. Outdated circular presented as breaking news
    res_old = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "Breaking news today: RBI just announced in 2023 that ₹2000 notes are being withdrawn immediately.",
        },
    )
    assert res_old.status_code == 201
    assert res_old.json()["overall_verdict"] == "Outdated"

    # 5. Opinion statement
    res_op = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "In my opinion, index investing feels calmer than day trading.",
        },
    )
    assert res_op.status_code == 201
    assert res_op.json()["overall_verdict"] == "Satirical or Opinion-Based"

    # 6. Insufficient evidence (must NOT falsely classify as Factually False)
    res_ins = test_client.post(
        "/api/investigations/analyze",
        headers=headers,
        json={
            "input_type": "text",
            "content": "Northern Meridian Logistics reported Q3 freight revenue of 418 million euros in Rotterdam.",
        },
    )
    assert res_ins.status_code == 201
    assert res_ins.json()["overall_verdict"] in {"Insufficient Evidence", "Unsupported"}


def test_image_ocr_pdf_upload_and_report_export(test_client):
    headers = register_and_get_headers(test_client, "multimodal@example.com")

    # Create a real PNG image with financial text for RapidOCR
    img = Image.new("RGB", (900, 180), "white")
    draw = ImageDraw.Draw(img)
    draw.text((30, 60), "Guaranteed 25% monthly profit! Join WhatsApp VIP trading group.", fill="black")
    img_buf = io.BytesIO()
    img.save(img_buf, format="PNG")
    img_buf.seek(0)

    ocr_resp = test_client.post(
        "/api/investigations/analyze-upload",
        headers=headers,
        data={"input_type": "image", "title": "Screenshot Ad"},
        files={"file": ("promo_ad.png", img_buf, "image/png")},
    )
    assert ocr_resp.status_code == 201, ocr_resp.text
    ocr_data = ocr_resp.json()
    assert ocr_data["input_type"] == "image"
    assert ocr_data["overall_verdict"] in {"Misleading", "Factually False"}

    # Create a real PDF in-memory for pypdf extraction
    pdf_buf = io.BytesIO()
    c = canvas.Canvas(pdf_buf)
    c.drawString(50, 750, "Bank deposits in India are insured up to Rs 5 lakh by DICGC.")
    c.save()
    pdf_buf.seek(0)

    pdf_resp = test_client.post(
        "/api/investigations/analyze-upload",
        headers=headers,
        data={"input_type": "pdf", "title": "Deposit PDF"},
        files={"file": ("deposit.pdf", pdf_buf, "application/pdf")},
    )
    assert pdf_resp.status_code == 201, pdf_resp.text
    pdf_data = pdf_resp.json()
    assert pdf_data["input_type"] == "pdf"
    report_id = pdf_data["report_id"]

    # Export real PDF report
    export_resp = test_client.post(
        f"/api/reports/{report_id}/export",
        headers=headers,
        json={"format": "pdf"},
    )
    assert export_resp.status_code == 200
    assert export_resp.headers["content-type"] == "application/pdf"
    assert export_resp.content.startswith(b"%PDF-")

    # Dashboard & Evidence Explorer endpoints
    dash = test_client.get("/api/dashboard/stats", headers=headers)
    assert dash.status_code == 200
    assert dash.json()["total_investigations"] == 2
    assert dash.json()["is_demo_fallback"] is False

    ev = test_client.get("/api/evidence/sources?q=RBI")
    assert ev.status_code == 200
    assert ev.json()["total_sources"] >= 1
