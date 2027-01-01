"""The website in English, Arabic and Persian."""
import json
import re
from pathlib import Path

import pytest
from playwright.sync_api import expect

from conftest import PASSWORD, emails_to, new_email

SOURCE = Path(__file__).parent.parent / "frontend/src"
TEXTS = {language: json.loads((SOURCE / f"locales/{language}.json").read_text("utf-8")) for language in ("en", "ar", "fa")}
MENU = ".language select"


def keys(texts, start=""):
    return {key: text for name, value in texts.items()
            for key, text in (keys(value, f"{start}{name}.") if isinstance(value, dict) else {start + name: value}).items()}


@pytest.fixture
def latin_words(page):
    """The English words on the page. In Arabic and Persian only names and codes may be left."""
    def read():
        text = page.locator("body").evaluate("""body => {
            const copy = body.cloneNode(true)
            copy.querySelectorAll('select, option, script, bdi').forEach((part) => part.remove())
            return [copy.textContent, ...[...body.querySelectorAll('[aria-label], [title]')].map((part) => part.ariaLabel + ' ' + part.title)].join(' ')
        }""")
        return set(re.findall(r"[A-Za-z]{3,}", text)) - {"InWinn", "PDF", "null"}
    return read


# The texts

@pytest.mark.parametrize("language", ["ar", "fa"])
def test_every_text_is_translated(language):
    english, other = keys(TEXTS["en"]), keys(TEXTS[language])
    assert english.keys() == other.keys()
    for key, text in other.items():
        assert text.strip(), key
        assert set(re.findall(r"{{\w+}}|</?a>", text)) == set(re.findall(r"{{\w+}}|</?a>", english[key])), key
        assert not set(text + english[key]) & set("\u2013\u2014"), key


def test_every_text_is_used_and_exists():
    code = "\n".join(file.read_text("utf-8") for file in SOURCE.rglob("*.js*") if "locales" not in file.parts)
    exact = set(re.findall(r"""['"`]([a-z]+\.\w+)['"`]""", code))
    groups = {key.split(".")[0] for key in keys(TEXTS["en"])}
    missing = {key for key in exact if key.split(".")[0] in groups} - set(keys(TEXTS["en"]))
    assert missing == set()
    # The name of a text is sometimes put together from two parts, so its last part is enough here
    unused = {key for key in keys(TEXTS["en"]) if not re.search(rf"\b{key.split('.')[1]}\b", code)}
    assert unused == set()


# Choosing a language

def test_the_language_menu(page):
    page.goto("/login")
    expect(page.locator("html")).to_have_attribute("dir", "ltr")
    page.locator(MENU).select_option("فارسی")
    expect(page.locator("html")).to_have_attribute("dir", "rtl")
    expect(page.get_by_role("heading", name="ورود")).to_be_visible()
    page.reload()
    expect(page.get_by_role("heading", name="ورود")).to_be_visible()
    page.locator(MENU).select_option("English")
    expect(page.locator("html")).to_have_attribute("dir", "ltr")


@pytest.mark.parametrize("browser_language, expected", [("fa-IR", "fa"), ("ar-AE", "ar"), ("de-DE", "en")])
def test_the_first_visit_uses_the_language_of_the_browser(new_context, browser_language, expected):
    visitor = new_context(locale=browser_language).new_page()
    visitor.goto("/login")
    expect(visitor.locator("html")).to_have_attribute("lang", expected)


def test_the_account_remembers_the_language(page, new_context, customer, log_in):
    log_in(customer)  # in English
    with page.expect_response("**/api/auth/me/language"):
        page.locator(MENU).select_option("العربية")
    expect(page.get_by_role("heading", name=TEXTS["ar"]["dashboard"]["title"])).to_be_visible()
    assert customer.api("GET", "/auth/me")["language"] == "ar"

    other_device = new_context().new_page()
    other_device.goto("/login")
    other_device.get_by_label("Email").fill(customer.email)
    other_device.get_by_label("Password").fill(PASSWORD)
    other_device.get_by_role("button", name="Login").click()
    expect(other_device.get_by_role("heading", name=TEXTS["ar"]["dashboard"]["title"])).to_be_visible()


def test_a_language_chosen_on_the_login_page_wins(page, customer):
    customer.api("PUT", "/auth/me/language", language="ar")
    texts = TEXTS["fa"]
    page.goto("/login")
    page.locator(MENU).select_option("fa")
    page.get_by_label(texts["login"]["email"]).fill(customer.email)
    page.get_by_label(texts["login"]["password"]).fill(PASSWORD)
    with page.expect_response(lambda answer: answer.url.endswith("/me/language") and answer.request.method == "PUT"):
        page.get_by_role("button", name=texts["login"]["submit"]).click()
    expect(page.get_by_role("heading", name=texts["dashboard"]["title"])).to_be_visible()
    assert customer.api("GET", "/auth/me")["language"] == "fa"


# Whole pages

@pytest.mark.parametrize("language", ["ar", "fa"])
@pytest.mark.parametrize("address", ["/login", "/register", "/forgot-password", "/reset-password?token=x", "/reset-password", "/verify-email"])
def test_no_english_before_the_login(page, latin_words, language, address):
    page.add_init_script(f"localStorage.language = '{language}'")
    page.goto(address)
    expect(page.get_by_role("heading").first).to_be_visible()
    assert latin_words() == set()


@pytest.mark.parametrize("language", ["ar", "fa"])
def test_no_english_for_a_customer(page, customer, log_in, latin_words, language):
    request = customer.send_request(name="برج", company_name="شرکت", client_full_name="علي")
    log_in(customer)
    customer.api("PUT", "/auth/me", full_name="علي")
    customer.api("PUT", "/auth/me/language", language=language)
    texts = TEXTS[language]
    page.goto("/dashboard")
    expect(page.locator(".request-card")).to_be_visible()
    assert latin_words() == set()
    page.get_by_role("button", name=texts["dashboard"]["delete"], exact=True).click()
    expect(page.get_by_role("dialog")).to_be_visible()
    assert latin_words() == set()
    page.goto("/settings")
    page.get_by_role("button", name=texts["settings"]["deleteTitle"]).click()
    assert latin_words() == set()
    page.goto(f"/designer?project={request['id']}")
    page.get_by_role("button", name=texts["designer"]["send"]).click()
    page.get_by_label(texts["form"]["deliver"]).check()
    assert latin_words() == set()


@pytest.mark.parametrize("language", ["ar", "fa"])
def test_no_english_in_the_admin_panel(page, customer, admin, log_in, latin_words, language):
    customer.send_request(name="برج")
    log_in(admin)
    page.add_init_script(f"localStorage.language = '{language}'")
    # The other tests use this admin in English at the same time, so the language is not saved in the account
    page.route("**/api/auth/me", lambda route: route.fulfill(json={**route.fetch().json(), "language": language}))
    page.goto("/admin")
    texts = TEXTS[language]["admin"]
    data = {"design", "colors"}  # the address of a photo
    for tab in ("Requests", "Statistics", "Users", "Colors"):
        page.locator(".tabs").get_by_role("button", name=texts[tab]).click()
        expect(page.get_by_text(TEXTS[language]["app"]["loading"])).to_have_count(0)
        if tab in ("Statistics", "Colors"):
            assert latin_words() <= data
        else:
            heads = page.locator("th").all_inner_texts() + page.locator("td button, td .badge").all_inner_texts()
            assert heads and not re.search("[A-Za-z]{3,}", " ".join(heads).replace("PDF", ""))


def test_the_browser_explains_a_wrong_field_in_the_right_language(page):
    page.add_init_script("localStorage.language = 'fa'")
    page.goto("/login")
    email = page.get_by_label(TEXTS["fa"]["login"]["email"])
    button = page.get_by_role("button", name=TEXTS["fa"]["login"]["submit"])
    for text, message in [("", "required"), ("no address", "email")]:
        email.fill(text)
        button.click()
        assert email.evaluate("field => field.validationMessage") == TEXTS["fa"]["fields"][message]


def test_the_backend_answers_in_the_same_language(page, customer, problems):
    texts = TEXTS["fa"]["login"]
    page.add_init_script("localStorage.language = 'fa'")
    page.goto("/login")
    page.get_by_label(texts["email"]).fill(customer.email)
    page.get_by_label(texts["password"]).fill("wrong")
    page.get_by_role("button", name=texts["submit"]).click()
    expect(page.get_by_role("alert")).to_have_text("ایمیل یا رمز عبور نادرست است")
    problems.clear()


def test_register_in_persian_and_get_a_persian_email(page):
    email, texts = new_email(), TEXTS["fa"]["register"]
    page.add_init_script("localStorage.language = 'fa'")
    page.goto("/register")
    for name, text in {"full_name": "علی", "email": email, "password": PASSWORD, "confirm_password": PASSWORD}.items():
        page.get_by_label(texts[name], exact=True).fill(text)
    for box in ("accept_terms", "accept_privacy"):
        page.get_by_label(re.sub("</?a>", "", texts[box])).check()
    page.get_by_role("button", name=texts["submit"]).click()
    expect(page).to_have_url("/login")
    [text] = emails_to(email)
    assert "حساب خود را تأیید کنید" in text and "سلام علی" in text


def test_the_door_is_never_mirrored(page, customer, log_in):
    """The side of the handle is part of the product."""
    customer.send_request()
    log_in(customer)
    places = []
    for language in ("en", "ar"):
        page.locator(MENU).select_option(language)
        expect(page.locator("html")).to_have_attribute("lang", language)
        places.append(page.locator(".door-picture").evaluate("door => door.querySelector('i').getBoundingClientRect().x - door.getBoundingClientRect().x"))
    assert places[0] == places[1]
