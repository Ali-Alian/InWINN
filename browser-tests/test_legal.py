"""The terms and the privacy policy. Their texts are in frontend/src/legal."""
import json
import re

import pytest
from playwright.sync_api import expect

from helpers import known_bug
from test_languages import SOURCE, TEXTS, latin_words  # noqa: F401 (a fixture)

LEGAL = SOURCE / "legal"
COMPANY = json.loads((LEGAL / "company.json").read_text("utf-8"))


@pytest.mark.parametrize("name", ["terms", "privacy"])
@pytest.mark.parametrize("language", ["en", "ar", "fa"])
def test_everybody_can_read_them(page, latin_words, language, name):  # noqa: F811
    page.add_init_script(f"localStorage.language = '{language}'")
    page.goto("/login")
    page.get_by_role("link", name=TEXTS[language]["legal"][name]).click()
    expect(page.get_by_role("heading", level=1)).to_have_text(TEXTS[language]["legal"][name])
    text = page.locator("main").inner_text()
    assert COMPANY["name"] in text and COMPANY["email"] in text
    assert not set(text) & set("#{}")
    if language != "en":
        assert latin_words() == set()


@pytest.mark.parametrize("name", ["terms", "privacy"])
def test_all_languages_say_the_same(name):
    """The same headlines and paragraphs in the same order, with InWinn's details in the same places."""
    def parts(language):
        text = (LEGAL / f"{name}.{language}.md").read_text("utf-8")
        assert not set(text) & set("\u2013\u2014")
        return [(line.split(" ")[0] if line.startswith("#") else "", sorted(re.findall(r"{\w+}", line))) for line in text.splitlines() if line]

    assert parts("en") == parts("ar") == parts("fa")


@known_bug("InWinn has not given its official name and address yet, see company.json")
def test_the_details_of_inwinn_are_complete():
    assert not [detail for detail in COMPANY.values() if "[" in detail]


def test_read_them_while_registering(page):
    page.goto("/register")
    page.get_by_label("Full Name").fill("Somebody")
    for link, title in [("terms and conditions", "Terms and conditions"), ("privacy policy", "Privacy policy")]:
        with page.expect_popup() as new_tab:
            page.locator("form").get_by_role("link", name=link).click()
        expect(new_tab.value.get_by_role("heading", name=title)).to_be_visible()
        expect(page.get_by_label(f"I accept the {link}")).not_to_be_checked()
    expect(page.get_by_label("Full Name")).to_have_value("Somebody")


def test_they_tell_the_truth_about_the_browser(page, customer, log_in):
    """The privacy policy says that there are no cookies, and only the language and the login in the browser."""
    log_in(customer)
    for address in ("/designer", "/settings"):
        page.goto(address)
        page.wait_for_load_state("networkidle")
    assert set(page.evaluate("Object.keys(localStorage)")) == {"language", "token"}
    assert page.evaluate("sessionStorage.length") == 0
    assert page.context.cookies() == []
    page.get_by_role("link", name="Privacy policy").click()
    expect(page.get_by_role("heading", name="Privacy policy")).to_be_visible()


def test_an_unknown_address_leads_to_the_app(page):
    page.goto("/no-such-page")
    expect(page).to_have_url(re.compile("/login$"))
