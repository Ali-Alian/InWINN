"""The customer's list of requests."""
import pytest
from playwright.sync_api import expect


def card(page, name):
    return page.locator(".project-card", has=page.get_by_role("heading", name=name, exact=True))


def decide(admin, request, status, comment=None):
    admin.api("PATCH", f"/admin/projects/{request['id']}/status", status=status, comment=comment)


def test_a_new_customer(page, customer, log_in):
    log_in(customer)
    expect(page.get_by_text("Welcome, Test Customer")).to_be_visible()
    expect(page.get_by_text("No requests yet.")).to_be_visible()
    expect(page.get_by_role("button", name="Admin Panel")).to_have_count(0)
    page.get_by_role("button", name="Create Request").click()
    expect(page).to_have_url("/designer")


def test_requests_and_answers(page, customer, admin, log_in, dialogs):
    for name in ("Waiting", "Yes", "No", "Cancelled"):
        customer.send_request(name=name, door_width=0.9, door_height=2.1, door_thickness=0.05)
    waiting, yes, no, cancelled = customer.requests()
    decide(admin, yes, "approved")
    decide(admin, no, "rejected", "This design is sold out")
    customer.api("PATCH", f"/projects/{cancelled['id']}/cancel")

    log_in(customer)
    assert page.locator(".project-card h3").all_inner_texts() == ["Cancelled", "No", "Yes", "Waiting"]  # newest first
    expect(page.get_by_role("button", name="New Request (4/10)")).to_be_visible()
    for name, status in [("Waiting", "Pending Approval"), ("Yes", "Approved"), ("No", "Rejected"), ("Cancelled", "Cancelled")]:
        expect(card(page, name).locator(".status-badge")).to_contain_text(status)
    expect(card(page, "No")).to_contain_text("This design is sold out")
    for text in ("Doors & Co", "Test Customer", "90 cm × 210 cm × 5 cm"):
        expect(card(page, "Waiting")).to_contain_text(text)

    expect(page.get_by_role("button", name="Cancel Request")).to_have_count(1)  # only the waiting one
    expect(page.get_by_role("button", name="Delete")).to_have_count(4)
    card(page, "Yes").get_by_role("heading").click()
    assert dialogs == ["This request is approved. Only pending requests can be edited."]
    expect(page).to_have_url("/dashboard")
    card(page, "Waiting").get_by_role("heading").click()
    expect(page).to_have_url(f"/designer?project={waiting['id']}")


def test_cancel_a_request(page, customer, log_in, dialogs):
    customer.send_request()
    log_in(customer)
    card(page, "Hotel").get_by_role("button", name="Cancel Request").click()
    expect(card(page, "Hotel").locator(".status-badge")).to_have_text("Cancelled")
    assert dialogs == ["Are you sure you want to cancel this request?"]
    assert customer.requests()[0]["status"] == "cancelled"


def test_delete_a_request(page, customer, log_in, dialogs):
    customer.send_request()
    log_in(customer)
    card(page, "Hotel").get_by_role("button", name="Delete").click()
    expect(page.get_by_text("No requests yet.")).to_be_visible()
    assert dialogs == ["Are you sure you want to delete this request? It will also be cancelled."]
    assert customer.requests() == []


def test_remove_an_approved_request(page, customer, admin, log_in, dialogs):
    request = customer.send_request()
    decide(admin, request, "approved")
    log_in(customer)
    card(page, "Hotel").get_by_role("button", name="Delete").click()
    expect(page.get_by_role("button", name="New Request (0/10)")).to_be_visible()
    assert dialogs == ["Remove this request from your list? InWinn still makes these doors."]
    assert request["id"] in [item["id"] for item in admin.api("GET", "/admin/projects?status=approved&limit=100")["items"]]


@pytest.mark.parametrize("button", ["Delete", "Cancel Request"])
def test_changing_your_mind(page, customer, log_in, button):
    customer.send_request()
    log_in(customer)
    page.evaluate("window.confirm = () => false")  # the customer clicks "Cancel" in the question box
    card(page, "Hotel").get_by_role("button", name=button).click()
    page.reload()
    expect(card(page, "Hotel").locator(".status-badge")).to_have_text("Pending Approval")


def test_download_the_pdf(page, customer, log_in):
    request = customer.send_request()
    log_in(customer)
    with page.expect_download() as download:
        card(page, "Hotel").get_by_role("button", name="Download PDF").click()
    assert download.value.suggested_filename == f"work_order_{request['id']}.pdf"
    assert download.value.path().read_bytes().startswith(b"%PDF")


def test_no_more_than_10_requests(page, customer, log_in, dialogs):
    for number in range(10):
        customer.send_request(name=f"Request {number}")
    log_in(customer)
    page.get_by_role("button", name="New Request (10/10)").click()
    assert "maximum of 10 requests" in dialogs[0]
    expect(page).to_have_url("/dashboard")
