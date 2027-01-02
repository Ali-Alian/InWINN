"""The pages for registering, logging in, the profile and the password."""
import pytest
from playwright.sync_api import expect

from conftest import PASSWORD, emails_to, link_for, new_email, register


def fill_register_form(page, email, repeat=PASSWORD):
    page.goto("/register")
    page.get_by_label("Full Name").fill("New Customer")
    page.get_by_label("Email").fill(email)
    page.get_by_label("Phone Number").fill("+971501234567")
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_label("Confirm Password").fill(repeat)
    page.get_by_label("I accept the terms and conditions").check()
    page.get_by_label("I accept the privacy policy").check()
    page.get_by_role("button", name="Register").click()


def fill_login_form(page, email, password=PASSWORD):
    page.get_by_label("Email").fill(email)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Login").click()


def test_register_confirm_and_log_in(page, problems):
    email = new_email()
    fill_register_form(page, email)
    expect(page).to_have_url("/login")
    expect(page.get_by_text("Your account is ready.")).to_be_visible()

    fill_login_form(page, email)
    expect(page.get_by_text("Please verify your email before logging in")).to_be_visible()
    problems.clear()  # the browser notes the refused login as an error

    page.goto(link_for(email, "verify-email"))
    expect(page.get_by_text("Your email is confirmed.")).to_be_visible()
    expect(page).to_have_url("/login")  # goes there by itself
    fill_login_form(page, email)
    expect(page).to_have_url("/dashboard")


def test_send_the_confirmation_again(page, problems):
    email = new_email()
    register(email)
    page.goto("/login")
    fill_login_form(page, email)
    page.get_by_role("button", name="Send the email again").click()
    expect(page.get_by_text("We have sent the email again.")).to_be_visible()
    assert len(emails_to(email, 2)) == 2
    problems.clear()


def test_register_refuses_two_different_passwords(page):
    fill_register_form(page, new_email(), repeat="something else")
    expect(page.get_by_text("Passwords do not match")).to_be_visible()


def test_register_refuses_an_email_that_is_taken(page, problems):
    email = new_email()
    register(email)
    fill_register_form(page, email)
    expect(page.get_by_text("Email already registered")).to_be_visible()
    problems.clear()


@pytest.mark.parametrize("box", ["accept_terms", "accept_privacy"])
def test_register_needs_both_checkboxes(page, box):
    fill_register_form(page, new_email(), repeat="something else")  # refused, so the filled form stays open
    page.get_by_label("Confirm Password").fill(PASSWORD)
    page.locator(f"[name={box}]").uncheck()
    page.get_by_role("button", name="Register").click()
    expect(page).to_have_url("/register")
    assert page.locator(f"[name={box}]").evaluate("box => box.matches(':invalid')")


def test_confirm_refuses_a_wrong_link(page, problems):
    page.goto("/verify-email?token=wrong")
    expect(page.get_by_text("Invalid verification token")).to_be_visible()
    problems.clear()
    page.goto("/verify-email")
    expect(page.get_by_text("This link is not complete.")).to_be_visible()
    page.get_by_role("link", name="Go to Login").click()
    expect(page).to_have_url("/login")


def test_log_in_with_a_wrong_password(page, customer, problems):
    page.goto("/login")
    fill_login_form(page, customer.email, "wrong")
    expect(page.get_by_text("Incorrect email or password")).to_be_visible()
    problems.clear()
    fill_login_form(page, customer.email)
    expect(page).to_have_url("/dashboard")


def test_log_out(page, customer, log_in):
    log_in(customer)
    page.reload()
    expect(page.get_by_role("heading", name="My Requests")).to_be_visible()  # stays logged in
    page.get_by_role("button", name="Logout").click()
    expect(page).to_have_url("/login")
    page.goto("/dashboard")
    expect(page).to_have_url("/login")


@pytest.mark.parametrize("address", ["/", "/dashboard", "/designer", "/settings", "/admin"])
def test_strangers_are_sent_to_the_login(page, address):
    page.goto(address)
    expect(page).to_have_url("/login")


def test_an_old_login_is_sent_to_the_login(page, problems):
    page.goto("/login")
    page.evaluate("localStorage.token = 'too old'")
    page.goto("/dashboard")
    expect(page).to_have_url("/login")
    problems.clear()


def test_links_between_the_pages(page):
    page.goto("/login")
    page.get_by_role("link", name="Register here").click()
    page.get_by_role("link", name="Login here").click()
    page.get_by_role("link", name="Forgot Password?").click()
    page.get_by_role("link", name="Back to Login").click()
    expect(page).to_have_url("/login")


# Password

def ask_for_reset(page, email):
    page.goto("/forgot-password")
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Send Reset Link").click()
    expect(page.get_by_text("If an account exists, a reset link has been sent to your email.")).to_be_visible()


def fill_reset_form(page, password, repeat):
    page.get_by_label("New Password").fill(password)
    page.get_by_label("Confirm Password").fill(repeat)
    page.get_by_role("button", name="Save Password").click()


def test_reset_the_password(page, customer, log_in):
    ask_for_reset(page, customer.email)
    page.goto(link_for(customer.email, "reset-password"))
    fill_reset_form(page, "a new password", "a new password")
    expect(page.get_by_text("Your new password is saved.")).to_be_visible()
    expect(page).to_have_url("/login")
    fill_login_form(page, customer.email, "a new password")
    expect(page).to_have_url("/dashboard")


def test_forgot_password_does_not_tell_which_emails_have_an_account(page):
    ask_for_reset(page, "nobody@example.com")


def test_reset_refuses(page, problems):
    page.goto("/reset-password")
    expect(page.get_by_text("This link is not complete.")).to_be_visible()
    page.goto("/reset-password?token=wrong")
    fill_reset_form(page, "long enough", "different")
    expect(page.get_by_text("Passwords do not match")).to_be_visible()
    fill_reset_form(page, "long enough", "long enough")
    expect(page.get_by_text("Invalid or expired reset token")).to_be_visible()
    problems.clear()


# Settings

def field(page, label):
    return page.get_by_label(label)


PROFILE = {
    "Full Name": "علي رضا", "Phone Number": "+98 912 000 0000",
    "Company Name": "Doors & Co", "Delivery Address": "1 Test Street",
}


def test_change_the_settings(page, customer, log_in):
    log_in(customer)
    page.get_by_role("link", name="Settings").click()
    expect(field(page, "Full Name")).to_have_value("Test Customer")
    for label, text in PROFILE.items():
        field(page, label).fill(text)
    page.get_by_role("button", name="Save Settings").click()
    expect(page.get_by_text("Your settings are saved.")).to_be_visible()
    page.reload()
    for label, text in PROFILE.items():
        expect(field(page, label)).to_have_value(text)


def test_refresh_the_settings_page(page, customer, log_in):
    log_in(customer)
    page.get_by_role("link", name="Settings").click()
    page.reload()
    expect(field(page, "Full Name")).to_have_value("Test Customer", timeout=3000)


def test_delete_the_account(page, customer, log_in, problems):
    log_in(customer)
    page.get_by_role("link", name="Settings").click()
    page.get_by_role("button", name="Delete my account").click()
    page.get_by_label("Your password").fill("wrong")
    page.get_by_role("button", name="Delete for good").click()
    expect(page.get_by_text("The password is not correct")).to_be_visible()
    page.get_by_label("Your password").fill(PASSWORD)
    page.get_by_role("button", name="Delete for good").click()
    expect(page).to_have_url("/login")
    fill_login_form(page, customer.email)
    expect(page.get_by_text("Incorrect email or password")).to_be_visible()
    problems.clear()
