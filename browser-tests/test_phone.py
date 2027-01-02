"""Every page on a phone. The iOS and Android apps will use the same pages."""
import pytest
from playwright.sync_api import expect


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 360, "height": 740}, "has_touch": True}


def fits(page):
    page.wait_for_load_state("networkidle")
    return page.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("language", ["en", "ar", "fa"])
@pytest.mark.parametrize("address", ["/login", "/register", "/forgot-password", "/reset-password?token=x", "/verify-email", "/terms", "/privacy"])
def test_pages_without_a_login(page, address, language):
    page.add_init_script(f"localStorage.language = '{language}'")
    page.goto(address)
    assert fits(page)


@pytest.mark.parametrize("language", ["en", "ar", "fa"])
@pytest.mark.parametrize("address", ["/dashboard", "/settings", "/designer"])
def test_pages_with_a_login(page, customer, log_in, address, language):
    customer.send_request(name="Hotel with quite a long name")
    log_in(customer)
    customer.api("PUT", "/auth/me/language", language=language)
    page.goto(address)
    expect(page.locator("html")).to_have_attribute("lang", language)
    expect(page.get_by_role("button").first).to_be_visible()
    assert fits(page)


@pytest.mark.parametrize("tab", ["Requests", "Statistics", "Users", "Colors"])
def test_the_admin_panel(page, customer, admin, log_in, tab):
    customer.send_request(name="Hotel with quite a long name")
    log_in(admin)
    page.get_by_role("link", name="Admin Panel").click()
    page.locator(".tabs").get_by_role("button", name=tab).click()
    expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible()
    assert fits(page)


def test_the_request_form(page, customer, log_in):
    log_in(customer)
    page.goto("/designer")
    page.get_by_role("button", name="Continue to request").click()
    box = page.get_by_role("dialog")
    expect(box).to_be_visible()
    assert box.evaluate("box => box.scrollWidth <= box.clientWidth")


def test_the_3d_view_is_big_enough(page, customer, log_in):
    log_in(customer)
    page.goto("/designer")
    expect(page.locator(".design-panel")).to_be_visible()
    assert page.locator(".canvas-container").bounding_box()["width"] > 300
