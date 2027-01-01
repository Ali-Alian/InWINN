"""The whole journey in one go, with two people at the same time: a customer and InWinn."""
from playwright.sync_api import expect

from conftest import PASSWORD, emails_to, link_for, new_email


def log_in(page, email):
    page.goto("/login")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(PASSWORD)
    page.get_by_role("button", name="Login").click()
    expect(page).to_have_url("/dashboard")


def test_from_registering_to_the_answer(page, new_context, admin):
    email = new_email()
    page.goto("/register")
    page.get_by_label("Full Name").fill("Hotel Builder")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_label("Confirm Password").fill(PASSWORD)
    page.get_by_label("I accept the terms and conditions").check()
    page.get_by_label("I accept the privacy policy").check()
    page.get_by_role("button", name="Register").click()
    expect(page).to_have_url("/login")
    page.goto(link_for(email, "verify-email"))
    expect(page.get_by_text("Your email is confirmed.")).to_be_visible()

    log_in(page, email)
    page.get_by_role("button", name="Choose your door").click()
    page.locator(".design-panel").get_by_role("button", name="D12 Arch").click()
    page.get_by_role("button", name="Continue to request").click()
    form = page.get_by_role("dialog")
    for name, text in {"name": "Tower", "company_name": "Builders", "client_full_name": "Hotel Builder", "client_phone": "+971501234567"}.items():
        form.locator(f"[name={name}]").fill(text)
    form.get_by_role("button", name="Send Request").click()
    expect(page.locator(".badge", has_text="Pending")).to_be_visible()

    inwinn = new_context().new_page()
    log_in(inwinn, admin.email)
    inwinn.get_by_role("link", name="Admin Panel").click()
    row = inwinn.get_by_role("row").filter(has_text=email)
    row.get_by_role("button", name="Reject").click()
    inwinn.get_by_role("textbox").fill("Design 12 is sold out")
    inwinn.get_by_role("dialog").get_by_role("button", name="Reject").click()
    expect(row).to_have_count(0)
    inwinn.get_by_role("group", name="Status").get_by_role("button", name="Rejected").click()
    expect(row).to_contain_text("Design 12 is sold out")

    page.reload()
    expect(page.locator(".request-card")).to_contain_text("Rejected")
    expect(page.locator(".request-card")).to_contain_text("Design 12 is sold out")
    email_text = emails_to(email, 2)[-1]
    assert "(Tower) has been rejected" in email_text and "Design 12 is sold out" in email_text
