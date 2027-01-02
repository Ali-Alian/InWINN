"""The admin panel of InWinn."""
import pytest
from playwright.sync_api import expect

from conftest import answer, new_email, register


@pytest.fixture
def admin_panel(page, admin, log_in):
    def open_panel(tab=None):
        log_in(admin)
        page.get_by_role("link", name="Admin Panel").click()
        expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible()
        if tab:
            page.locator(".tabs").get_by_role("button", name=tab).click()
    return open_panel


def show(page, status):
    page.get_by_role("group", name="Status").get_by_role("button", name=status).click()


def row(page, text):
    return page.get_by_role("row").filter(has_text=text)


def test_customers_cannot_open_it(page, customer, log_in):
    log_in(customer)
    page.goto("/admin")
    expect(page).to_have_url("/dashboard")


def test_refresh_the_admin_panel(page, admin_panel):
    admin_panel()
    page.reload()
    expect(page.get_by_role("heading", name="Admin Panel")).to_be_visible(timeout=3000)


def test_back_and_log_out(page, admin_panel):
    admin_panel()
    page.get_by_role("link", name="My Requests").click()
    expect(page).to_have_url("/dashboard")
    page.get_by_role("link", name="Admin Panel").click()
    page.get_by_role("button", name="Logout").click()
    expect(page).to_have_url("/login")


# Requests

def test_a_request_in_the_list(page, customer, admin_panel):
    color = next(color for color in customer.api("GET", "/woods/") if color["texture_url"].startswith("/"))
    request = customer.send_request(
        quantity=8, door_width=0.9, door_height=2.1, door_thickness=0.05, door_color_url=color["texture_url"],
        delivery_method="delivery", delivery_address="1 Test Street",
    )
    admin_panel()
    for text in [
        f"#{request['id']}", "Pending", "Hotel", "Doors & Co", "Test Customer", "+971501234567", "90 × 210 × 5",
        "Quantity: 8", f"Door: {color['name']}", "Frame: Black #212121", "Delivery", "1 Test Street",
    ]:
        expect(row(page, customer.email)).to_contain_text(text)


def test_the_list_shows_the_design(page, customer, admin_panel):
    customer.send_request(door_design_id=7)
    admin_panel()
    expect(row(page, customer.email)).to_contain_text("D7 Capsule")


def test_approve(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_role("button", name="Approve").click()
    expect(page.get_by_text("This answer is final")).to_be_visible()
    page.get_by_role("dialog").get_by_role("button", name="Approve").click()
    expect(row(page, customer.email)).to_have_count(0)  # it is no longer pending
    show(page, "Approved")
    expect(row(page, customer.email)).to_contain_text("Approved")
    expect(row(page, customer.email).get_by_role("button", name="Approve")).to_have_count(0)
    expect(row(page, customer.email).get_by_role("button", name="Reject")).to_have_count(0)
    assert customer.requests()[0]["status"] == "approved"


def test_reject(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_role("button", name="Reject").click()
    page.get_by_role("button", name="Cancel", exact=True).click()  # closes the box, changes nothing
    assert customer.requests()[0]["status"] == "pending"

    row(page, customer.email).get_by_role("button", name="Reject").click()
    page.get_by_role("textbox").fill("This design is sold out")
    page.get_by_role("dialog").get_by_role("button", name="Reject").click()
    expect(row(page, customer.email)).to_have_count(0)
    show(page, "Rejected")
    expect(row(page, customer.email)).to_contain_text("Rejected")
    expect(row(page, customer.email)).to_contain_text("This design is sold out")
    request = customer.requests()[0]
    assert (request["status"], request["rejection_reason"]) == ("rejected", "This design is sold out")


def test_reject_needs_a_reason(page, customer, admin_panel):
    customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_role("button", name="Reject").click()
    button = page.get_by_role("dialog").get_by_role("button", name="Reject")
    expect(button).to_be_disabled()
    page.get_by_role("textbox").fill("   ")
    expect(button).to_be_disabled()
    page.get_by_role("textbox").fill("Sold out")
    expect(button).to_be_enabled()


def test_a_request_that_the_customer_just_cancelled(page, customer, admin_panel, problems):
    request = customer.send_request()
    admin_panel()
    row(page, customer.email).get_by_role("button", name="Approve").click()
    customer.api("PATCH", f"/projects/{request['id']}/cancel")
    page.get_by_role("dialog").get_by_role("button", name="Approve").click()
    expect(page.get_by_text("This request is already cancelled.")).to_be_visible()
    problems.clear()


def test_download_the_work_order(page, customer, admin_panel):
    request = customer.send_request()
    admin_panel()
    with page.expect_download() as download:
        row(page, customer.email).get_by_role("button", name="Download PDF").click()
    assert download.value.suggested_filename == f"work_order_{request['id']}.pdf"
    assert download.value.path().read_bytes().startswith(b"%PDF")


def test_pages_of_20(page, admin, admin_panel):
    while admin.api("GET", "/admin/users")["total"] <= 20:
        register(new_email())
    total = admin.api("GET", "/admin/users")["total"]
    admin_panel("Users")
    expect(page.locator("tbody tr")).to_have_count(20)
    expect(page.get_by_role("button", name="Previous")).to_be_disabled()
    first = page.locator("tbody tr").first.inner_text()
    for number in range(2, -(-total // 20) + 1):
        page.get_by_role("button", name="Next").click()
        expect(page.get_by_text(f"Page {number} of")).to_be_visible()
        expect(page.locator("tbody tr").first).not_to_have_text(first)
    expect(page.get_by_role("button", name="Next")).to_be_disabled()


def test_every_status_has_its_own_list(page, customer, admin, admin_panel):
    for status in ("approved", "rejected", "cancelled"):
        request = customer.send_request(name=f"This is {status}")
        if status == "cancelled":
            customer.api("PATCH", f"/projects/{request['id']}/cancel")
        else:
            admin.api("PATCH", f"/admin/projects/{request['id']}/status", status=status, comment="Because")
    customer.send_request(name="This is pending")
    admin_panel()
    for status in ("Pending", "Approved", "Rejected", "Cancelled"):
        show(page, status)
        expect(row(page, customer.email)).to_have_count(1)
        expect(row(page, customer.email)).to_contain_text(f"This is {status.lower()}")


# The other tabs

def test_statistics(page, admin, admin_panel):
    admin_panel("Statistics")
    stats = admin.api("GET", "/admin/stats")
    for title, key in [
        ("Total Users", "total_users"), ("Active Users", "active_users"), ("Total Requests", "total_projects"), ("Colors", "total_woods"),
        ("Door Designs", "total_door_designs"), ("Frame Designs", "total_frame_designs"), ("3D Models", "total_models"),
    ]:
        line = page.locator(".admin-numbers div", has=page.get_by_text(title, exact=True))
        expect(line.locator("dd")).to_have_text(str(stats[key]))


def test_users(page, customer, admin, admin_panel):
    admin_panel("Users")
    user = row(page, customer.email)
    user.get_by_role("button", name="Deactivate").click()
    expect(user).to_contain_text("Inactive")
    user.get_by_role("button", name="Activate").click()
    expect(user.get_by_role("button", name="Deactivate")).to_be_visible()
    user.get_by_role("button", name="Delete").click()
    assert "Test Customer" in answer(page, "Cancel")
    expect(user).to_have_count(1)
    user.get_by_role("button", name="Delete").click()
    answer(page, "Delete")
    expect(user).to_have_count(0)


def test_a_user_with_requests_cannot_be_deleted(page, customer, admin_panel, problems):
    customer.send_request()
    admin_panel("Users")
    row(page, customer.email).get_by_role("button", name="Delete").click()
    answer(page, "Delete")
    expect(page.get_by_role("alert")).to_contain_text("Please deactivate it instead.")
    expect(row(page, customer.email)).to_have_count(1)
    problems.clear()


def test_colors(page, admin, admin_panel):
    admin_panel("Colors")
    for label, text in {"English": "Browser test color", "Arabic": "لون", "Persian": "رنگ", "Color code": "#123ABC"}.items():
        page.get_by_label(label).fill(text)
    page.get_by_role("button", name="Add Color").click()
    color = page.locator(".color-card", has_text="Browser test color")
    expect(color).to_contain_text("#123ABC")
    [saved] = [color for color in admin.api("GET", "/woods/") if color["name"] == "Browser test color"]
    assert (saved["name_ar"], saved["name_fa"]) == ("لون", "رنگ")
    color.get_by_role("button", name="Delete").click()
    assert "Browser test color" in answer(page, "Delete")
    expect(color).to_have_count(0)
    assert "Browser test color" not in [color["name"] for color in admin.api("GET", "/woods/")]
