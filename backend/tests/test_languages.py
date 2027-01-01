"""Answers, emails and work orders in English, Arabic and Persian."""
import ast
import re
from pathlib import Path

import pytest
from test_pdf import text_of

from app.catalog import COLORS
from app.language import TEXTS, say
from app.routers.projects import CATALOG, SIZES
from helpers import PASSWORD, numbers

APP = Path(__file__).parent.parent / "app"
LANGUAGES = ("ar", "fa")


def sentences():
    """Every sentence in the code that somebody can read, found in the calls of say(), t() and section() and in detail=."""
    for file in APP.rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text("utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            used = [word.value for word in node.keywords if word.arg == "detail"]
            if getattr(node.func, "id", "") in ("say", "t", "section"):
                used += node.args[:1]
            for part in used:
                for text in [part.body, part.orelse] if isinstance(part, ast.IfExp) else [part]:
                    if isinstance(text, ast.Constant):
                        yield text.value
    yield from (f"This request is already {status}." for status in ("approved", "rejected", "cancelled"))
    fields = ["door color", "frame color", "door design", *(size.replace("_", " ") for size in SIZES)]
    yield from (f"This {field} is not available." for field in fields)


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_sentence_is_translated(language):
    found = set(sentences())
    assert len(found) > 50 and "Email already registered" in found
    assert found - set(TEXTS[language]) == set()


@pytest.mark.parametrize("language", LANGUAGES)
def test_translations_are_complete(language):
    for english, translation in TEXTS[language].items():
        assert sorted(re.findall(r"{\w+}", english)) == sorted(re.findall(r"{\w+}", translation)), english
        assert translation.strip() and not set(translation) & set("\u2013\u2014")


@pytest.mark.parametrize("header, expected", [
    ("fa", "ایمیل یا رمز عبور نادرست است"), ("ar-AE,ar;q=0.9", "البريد الإلكتروني أو كلمة المرور غير صحيحة"),
    ("en", "Incorrect email or password"), ("de", "Incorrect email or password"), ("", "Incorrect email or password"),
])
def test_answers_in_the_language_of_the_website(client, header, expected):
    answer = client.post("/api/auth/login", data={"username": "nobody@example.com", "password": "x"}, headers={"Accept-Language": header})
    assert answer.status_code == 401 and answer.json()["detail"] == expected
    assert answer.headers["www-authenticate"] == "Bearer"


def test_wrong_values_are_explained_without_english(customer):
    answer = customer.put("/api/auth/me", json={"full_name": ""}, headers={"Accept-Language": "fa"})
    assert answer.status_code == 422 and answer.json()["detail"] == TEXTS["fa"]["Please check what you have entered."]


def test_choose_a_language(customer):
    assert customer.get("/api/auth/me").json()["language"] is None
    assert customer.put("/api/auth/me/language", json={"language": "fa"}).json()["language"] == "fa"
    assert customer.put("/api/auth/me/language", json={"language": "de"}).status_code == 422
    customer.put("/api/auth/me", json={"full_name": "New"})
    assert customer.get("/api/auth/me").json()["language"] == "fa"


@pytest.mark.parametrize("language", LANGUAGES)
def test_account_emails_in_the_language_of_the_customer(client, emails, language):
    email = f"language{next(numbers)}@example.com"
    client.post("/api/auth/register", headers={"Accept-Language": language}, json={
        "email": email, "full_name": "Ali", "password": PASSWORD, "confirm_password": PASSWORD, "accept_terms": True, "accept_privacy": True,
    })
    client.post("/api/auth/forgot-password", json={"email": email})
    [(_, confirm, confirm_text), (_, reset, reset_text)] = emails()
    assert confirm == say("Verify Your Account", language) != "Verify Your Account"
    assert reset == say("Password Reset Request", language) != "Password Reset Request"
    assert "Ali" in confirm_text and "http://frontend.test/verify-email?token=" in confirm_text
    assert "http://frontend.test/reset-password?token=" in reset_text


@pytest.mark.parametrize("status, expected", [("approved", "تأیید شد"), ("rejected", "رد شد")])
def test_the_answer_in_the_language_of_the_customer(customer, decide, emails, status, expected):
    customer.put("/api/auth/me/language", json={"language": "fa"})
    request = customer.send_request(name="Tower {name}")  # such a name must not break the text
    decide(request, status, "Because {reason}")  # written by an admin who uses English
    [(_, subject, text)] = emails()
    assert str(request["id"]) in subject and expected in subject
    for part in (expected, customer.full_name, "Tower {name}", "Because {reason}"):
        assert part in text


def test_requests_carry_the_names_in_all_languages(customer):
    request = customer.send_request(door_design_id=7)
    assert request["door_design"] == {"name": "D7 Capsule", "name_ar": "D7 كبسولة", "name_fa": "D7 کپسول"}
    assert request["door_color"]["name_fa"] == "گردو" and request["frame_color"]["name_ar"] == "أسود"


def test_an_admin_adds_a_color_with_all_names(admin):
    names = {"name": "Three names", "name_ar": "ثلاثة", "name_fa": "سه"}
    color = admin.post("/api/woods/", json={**names, "texture_url": "#102030"}).json()
    assert {key: color[key] for key in names} == names
    admin.delete(f"/api/woods/{color['id']}")


@pytest.mark.parametrize("language", LANGUAGES)
def test_the_work_order_in_arabic_and_persian(customer, language):
    request = customer.send_request(name="برج دبي", delivery_method="delivery", delivery_address="1 Test Street " * 20)
    pdf = customer.get(f"/api/export/{request['id']}/pdf", headers={"Accept-Language": language})
    text = text_of(pdf.content)
    assert pdf.status_code == 200 and "Doors & Co" in text
    for translated in (TEXTS[language]["Quantity"], TEXTS[language]["Pending"], COLORS["Walnut"][LANGUAGES.index(language)]):
        assert translated in text
    for english in ("Quantity", "Frame depth", "Pending", "Walnut"):
        assert english not in text
