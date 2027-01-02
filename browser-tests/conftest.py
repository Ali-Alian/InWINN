"""Shared setup for the browser tests.

A real browser clicks through the finished website, with the real backend behind it.
Every test makes its own customer, so the tests never get in each other's way.
"""
import os
import re
import time
from itertools import count
from pathlib import Path

import pytest
import requests
from playwright.sync_api import expect

WEBSITE = os.environ.get("WEBSITE", "http://localhost:8080")
API = os.environ.get("API", "http://localhost:8000")
EMAILS = Path(os.environ.get("EMAILS", "/emails/log"))  # the output of the backend, with every email it "sent"
PASSWORD = "test-password"
ADMIN_EMAIL = "admin@example.com"  # made by docker-compose.test.yml
numbers = count(1)

expect.set_options(timeout=10_000)


@pytest.fixture(scope="session")
def base_url():
    return WEBSITE


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {**browser_type_launch_args, "args": ["--enable-unsafe-swiftshader"]}  # 3D without a graphics card


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1440, "height": 900}}


class Account:
    """Somebody with a login. api() talks to the backend directly, to prepare or check things."""

    def __init__(self, email):
        self.email = email
        login = requests.post(f"{API}/api/auth/login", data={"username": email, "password": PASSWORD})
        login.raise_for_status()
        self.token = login.json()["access_token"]

    def api(self, method, path, **data):
        answer = requests.request(method, f"{API}/api{path}", json=data or None, headers={"Authorization": f"Bearer {self.token}"})
        answer.raise_for_status()
        return answer.json() if answer.content else None

    def requests(self):
        return self.api("GET", "/projects/")

    def send_request(self, **data):
        return self.api("POST", "/projects/", **{
            "name": "Hotel", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
            "door_design_id": 3, "door_color_url": "/design/colors/walnut.jpg", "frame_color_url": "#212121", "quantity": 2, "delivery_method": "pickup", **data,
        })


def new_email():
    return f"browser{os.getpid()}-{next(numbers)}@example.com"


def emails_to(email, count=1):
    """The emails that somebody got. The app sends them a moment after its answer, so this waits for them."""
    for _ in range(100):
        found = EMAILS.read_text().split(f"MOCK EMAIL TO: {email}\n")[1:]
        if len(found) >= count and "\n****" in found[-1]:
            break
        time.sleep(0.1)
    return [text.split("\n****")[0] for text in found]


def link_for(email, page):
    """The newest link that was emailed to somebody: link_for(email, "verify-email")"""
    for _ in range(50):
        links = re.findall(rf"http\S+/{page}\?token=\S+", "\n".join(emails_to(email)))
        if links:
            return links[-1]
        time.sleep(0.1)
    raise AssertionError(f"No email with a link to {page}")


def register(email, name="Test Customer"):
    requests.post(f"{API}/api/auth/register", json={
        "email": email, "full_name": name, "password": PASSWORD, "confirm_password": PASSWORD,
        "accept_terms": True, "accept_privacy": True,
    }).raise_for_status()


@pytest.fixture
def customer():
    email = new_email()
    register(email)
    token = link_for(email, "verify-email").split("token=")[1]
    requests.post(f"{API}/api/auth/verify-email", json={"token": token}).raise_for_status()
    return Account(email)


@pytest.fixture(scope="session")
def admin():
    return Account(ADMIN_EMAIL)


@pytest.fixture
def other_websites():
    """Addresses outside our own app that the page asked for. Every test fails if there are any."""
    return []


@pytest.fixture
def problems():
    """Errors in the browser console. Every test fails at the end if there are any.

    A test that causes an error on purpose calls problems.clear() after checking the result.
    """
    return []


def answer(page, button):
    """Clicks a button in the question box and returns the text of the question."""
    box = page.get_by_role("dialog")
    question = box.locator("p").inner_text()
    box.get_by_role("button", name=button, exact=True).click()
    expect(box).to_have_count(0)
    return question


@pytest.fixture(autouse=True)
def watch(page, other_websites, problems):
    def outside(route):
        other_websites.append(route.request.url)
        route.abort()

    def refuse(dialog):  # the app has its own boxes, see frontend/src/messages.js
        problems.append(f"A box of the browser: {dialog.message}")
        dialog.accept()

    page.route(lambda url: not url.startswith((WEBSITE, API, "blob:", "data:")), outside)
    page.on("console", lambda message: problems.append(message.text) if message.type == "error" else None)
    page.on("pageerror", lambda error: problems.append(str(error)))
    page.on("dialog", refuse)
    yield
    assert problems == []
    assert other_websites == []  # the app must not depend on other websites


@pytest.fixture
def log_in(page):
    """Logs in with the form and waits for the dashboard."""
    def log_in(account):
        page.goto("/login")
        page.get_by_label("Email").fill(account.email)
        page.get_by_label("Password").fill(PASSWORD)
        page.get_by_role("button", name="Login").click()
        expect(page.get_by_role("heading", name="My Requests")).to_be_visible()
        expect(page.get_by_text("Loading...")).to_have_count(0)
    return log_in
