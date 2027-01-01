"""The factory work order as a PDF."""
import re
from io import BytesIO

import pytest
from pypdf import PdfReader

from app.models import Project



def text_of(pdf):
    return " ".join(page.extract_text() for page in PdfReader(BytesIO(pdf)).pages)


def download(account, request):
    return account.get(f"/api/export/{request['id']}/pdf")


def test_the_work_order(customer, admin):
    request = customer.send_request(
        name="Hotel (north)", company_name="Doors and Co", client_full_name="Test Customer", client_phone="+971501234567",
        quantity=8, door_width=0.9, door_height=2.1, door_thickness=0.05, door_design_id=7,
        door_color_url="#212121", frame_color_url="#FAFAFA", delivery_method="delivery", delivery_address="1 Test Street",
    )
    for account in (customer, admin):
        pdf = download(account, request)
        assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf"
        assert f"work_order_{request['id']}.pdf" in pdf.headers["content-disposition"]
        text = text_of(pdf.content)
        for expected in [
            f"#{request['id']}", "Hotel (north)", "Doors and Co", "Test Customer", "+971501234567", "90 cm", "210 cm", "5 cm", "15 cm",
            "8 doors", "D7 Capsule", "Black (#212121)", "White (#FAFAFA)", "Pending", "Delivery", "1 Test Street",
        ]:
            assert expected in text


def test_an_older_request_with_only_a_name(customer, db):
    request = Project(user_id=customer.id, name="Old")
    db.add(request)
    db.commit()
    assert "N/A" in text_of(download(customer, {"id": request.id}).content)


def test_the_work_order_shows_the_answer(customer, decide, admin):
    request = customer.send_request(delivery_address="Not needed")
    decide(request, "approved")
    text = text_of(download(admin, request).content)
    assert re.search(r"Approved on \d{4}-\d\d-\d\d", text) and "Self pickup" in text and "Not needed" not in text


def test_nobody_else_can_download_it(customer, new_account):
    request = customer.send_request()
    assert download(new_account(), request).status_code == 403
    assert download(customer, {"id": 999999}).status_code == 404


@pytest.mark.parametrize("name", ["فندق دبي", "هتل چهار فصل پ گ ژ", "Hotel “Star” 5 €"])
def test_the_work_order_in_other_languages(customer, name):
    assert download(customer, customer.send_request(name=name)).status_code == 200


def test_the_work_order_shows_color_names(customer):
    color = next(color for color in customer.get("/api/woods/").json() if color["texture_url"].startswith("/"))
    text = text_of(download(customer, customer.send_request(
        wood_id=color["id"], door_color_url=color["texture_url"], frame_color_url=color["texture_url"],
    )).content)
    assert text.count(color["name"]) == 2 and "/design/" not in text
