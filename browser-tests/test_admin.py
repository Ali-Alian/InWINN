"""The admin panel of InWinn."""
import pytest
from playwright.sync_api import expect

from helpers import known_bug


@pytest.fixture
def admin_panel(page, admin, log_in):
    def open_panel(tab=None):
        log_in(admin)
        page.get_by_role("button", name="Admin Panel").click()
        expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible()
        if tab:
            page.locator(".admin-tabs").get_by_role("button", name=tab).click()
    return open_panel


def row(page, text):
    return page.get_by_role("row").filter(has_text=text)


def test_customers_cannot_open_it(page, customer, log_in):
    log_in(customer)
    page.goto("/admin")
    expect(page).to_have_url("/dashboard")


@known_bug("refreshing the admin panel throws the admin out")
def test_refresh_the_admin_panel(page, admin_panel):
    admin_panel()
    page.reload()
    expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible(timeout=3000)


def test_back_and_log_out(page, admin_panel):
    admin_panel()
    page.get_by_role("button", name="Back to Dashboard").click()
    expect(page).to_have_url("/dashboard")
    page.get_by_role("button", name="Admin Panel").click()
    page.get_by_role("button", name="Logout").click()
    expect(page).to_have_url("/login")


# Requests

def test_a_request_in_the_list(page, customer, admin_panel):
    color = next(color for color in customer.api("GET", "/woods/") if color["texture_url"].startswith("/"))
    request = customer.send_request(
        quantity=8, door_width=0.9, door_height=2.1, door_thickness=0.05, door_color_url=color["texture_url"],
        frame_color_url="#010203", delivery_method="delivery", delivery_address="1 Test Street",
    )
    admin_panel()
    for text in [
        f"#{request['id']}", "Pending", "Hotel", "Doors & Co", "Test Customer", "+971501234567", "0.9m W x 2.1m H x 0.05m T",
        "Qty: 8", f"Door: {color['name']}", "Frame: Custom Color", "Delivery", "1 Test Street",
    ]:
        expect(row(page, customer.email)).to_contain_text(text)


@known_bug("the admin list does not show which design was chosen")
def test_the_list_shows_the_design(page, customer, admin_panel):
    customer.send_request(door_design_id=7)
    admin_panel()
    expect(row(page, customer.email)).to_contain_text("Design 7", timeout=3000)


def test_approve(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_title("Approve Project").click()
    expect(page.get_by_text("Are you sure you want to approve")).to_be_visible()
    page.get_by_role("button", name="Confirm Approval").click()
    expect(row(page, customer.email)).to_contain_text("Approved")
    expect(row(page, customer.email).get_by_title("Approve Project")).to_have_count(0)
    expect(row(page, customer.email).get_by_title("Reject Project")).to_have_count(0)
    assert customer.requests()[0]["status"] == "approved"


def test_reject(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_title("Reject Project").click()
    page.get_by_role("button", name="Cancel").click()  # closes the box, changes nothing
    assert customer.requests()[0]["status"] == "pending"

    row(page, customer.email).get_by_title("Reject Project").click()
    page.get_by_role("textbox").fill("This design is sold out")
    page.get_by_role("button", name="Confirm Rejection").click()
    expect(row(page, customer.email)).to_contain_text("Rejected")
    expect(row(page, customer.email)).to_contain_text("This design is sold out")
    request = customer.requests()[0]
    assert (request["status"], request["rejection_reason"]) == ("rejected", "This design is sold out")


@known_bug("the admin can reject a request without a reason")
def test_reject_needs_a_reason(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_title("Reject Project").click()
    button = page.get_by_role("button", name="Confirm Rejection")
    if button.is_enabled():
        button.click()
        page.wait_for_timeout(1000)
    assert customer.requests()[0]["status"] == "pending"


def test_download_the_work_order(page, customer, admin_panel):
    request = customer.send_request()
    admin_panel()
    with page.expect_download() as download:
        row(page, customer.email).get_by_title("Download PDF").click()
    assert download.value.suggested_filename == f"work_order_{request['id']}.pdf"
    assert download.value.path().read_bytes().startswith(b"%PDF")


def test_pages_of_20_requests(page, customer, admin, admin_panel):
    oldest = customer.send_request(name="The oldest")
    while admin.api("GET", "/admin/projects")["total"] <= 20 or oldest["id"] in [
        request["id"] for request in admin.api("GET", "/admin/projects")["items"]
    ]:
        other = customer.send_request(name="Newer")
        customer.api("PATCH", f"/projects/{other['id']}/cancel")
        if len(customer.requests()) == 10:
            break
    total = admin.api("GET", "/admin/projects")["total"]
    admin_panel()
    expect(page.locator("tbody tr")).to_have_count(min(total, 20))
    if total > 20:
        expect(page.get_by_text("Page 1 of")).to_be_visible()
        expect(page.get_by_role("button", name="Previous")).to_be_disabled()
        first = page.locator("tbody tr").first.inner_text()
        page.get_by_role("button", name="Next").click()
        expect(page.get_by_text("Page 2 of")).to_be_visible()
        expect(page.locator("tbody tr").first).not_to_have_text(first)
        page.get_by_role("button", name="Previous").click()
        expect(page.get_by_text("Page 1 of")).to_be_visible()


# The other tabs

def test_statistics(page, admin, admin_panel):
    admin_panel("Statistics")
    stats = admin.api("GET", "/admin/stats")
    for title, key in [
        ("Total Users", "total_users"), ("Active Users", "active_users"), ("Total Projects", "total_projects"), ("Colors", "total_woods"),
        ("Door Designs", "total_door_designs"), ("Frame Designs", "total_frame_designs"), ("3D Models", "total_models"),
    ]:
        card = page.locator(".stat-card", has=page.get_by_role("heading", name=title, exact=True))
        expect(card.locator("p")).to_have_text(str(stats[key]))


def test_users(page, customer, admin, admin_panel, dialogs):
    admin_panel("Users")
    user = row(page, customer.email)
    user.get_by_role("button", name="Deactivate").click()
    expect(user).to_contain_text("Inactive")
    user.get_by_role("button", name="Activate").click()
    expect(user.get_by_role("button", name="Deactivate")).to_be_visible()
    expect(row(page, admin.email).get_by_role("button", name="Delete")).to_have_count(0)

    user.get_by_role("button", name="Delete").click()
    expect(user).to_have_count(0)
    assert dialogs == ["Are you sure you want to delete this user?"]


def test_colors(page, admin, admin_panel, dialogs):
    admin_panel("Colors")
    form = page.locator("form")
    form.locator("input").nth(0).fill("Browser test color")
    form.locator("input").nth(1).fill("#123ABC")
    form.get_by_role("button", name="Add Color").click()
    color = page.locator(".wood-admin-card", has_text="Browser test color")
    expect(color).to_contain_text("#123ABC")
    color.get_by_role("button", name="Delete").click()
    expect(color).to_have_count(0)
    assert dialogs == ["Are you sure you want to delete this color?"]
    assert "Browser test color" not in [color["name"] for color in admin.api("GET", "/woods/")]
