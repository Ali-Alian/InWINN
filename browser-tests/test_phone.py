"""Every page on a phone. The iOS and Android apps will use the same pages."""
import pytest
from playwright.sync_api import expect

from helpers import known_bug


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 360, "height": 740}, "has_touch": True}


def fits(page):
    page.wait_for_load_state("networkidle")
    return page.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("address", ["/login", "/register", "/forgot-password", "/reset-password?token=x", "/verify-email"])
def test_pages_without_a_login(page, address):
    page.goto(address)
    assert fits(page)


@pytest.mark.parametrize("address", ["/dashboard", "/settings", "/designer"])
def test_pages_with_a_login(page, customer, log_in, address):
    customer.send_request(name="Hotel with quite a long name")
    log_in(customer)
    page.goto(address)
    expect(page.get_by_role("button").first).to_be_visible()
    assert fits(page)


@known_bug("on a phone the admin panel is wider than the screen")
def test_the_admin_panel(page, admin, log_in):
    log_in(admin)
    page.get_by_role("button", name="Admin Panel").click()
    expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible()
    assert fits(page)


@known_bug("on a phone the 3D view is only 40 pixels wide")
def test_the_3d_view_is_big_enough(page, customer, log_in):
    log_in(customer)
    page.goto("/designer")
    expect(page.locator(".design-panel")).to_be_visible()
    assert page.locator(".canvas-container").bounding_box()["width"] > 300
