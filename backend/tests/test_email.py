"""Sending emails, with a pretend mail server."""
import asyncio
import smtplib
import time
from email import message_from_string

import httpx
import pytest

from app.config import settings
from app.main import app
from app.utils import send_automated_email


@pytest.fixture
def mail_server(monkeypatch):
    calls = []

    class PretendServer:
        def __init__(self, server, port, **options):
            calls.append((type(self).__name__, server, port))
            calls.append(("options", options))

        def __getattr__(self, name):
            return lambda *args, **options: calls.extend([(name, *args), ("options", options)])

    monkeypatch.setattr(settings, "SMTP_EMAIL", "doors@inwinn.test")
    monkeypatch.setattr(settings, "SMTP_PASSWORD", "secret")
    monkeypatch.setattr(smtplib, "SMTP", type("SMTP", (PretendServer,), {}))
    monkeypatch.setattr(smtplib, "SMTP_SSL", type("SMTP_SSL", (PretendServer,), {}))
    return calls


@pytest.mark.parametrize("port, expected", [
    (465, ["SMTP_SSL", "login", "sendmail", "quit"]),
    (587, ["SMTP", "starttls", "login", "sendmail", "quit"]),
])
def test_send_an_email(mail_server, monkeypatch, port, expected):
    monkeypatch.setattr(settings, "SMTP_PORT", port)
    send_automated_email("customer@example.com", "سلام", "متن ایمیل")

    assert [call[0] for call in mail_server if call[0] != "options"] == expected
    assert ("login", "doors@inwinn.test", "secret") in mail_server
    [(_, sender, to, raw)] = [call for call in mail_server if call[0] == "sendmail"]
    message = message_from_string(raw)
    assert (sender, to, message["To"]) == ("doors@inwinn.test", "customer@example.com", "customer@example.com")
    assert message.get_payload()[0].get_payload(decode=True).decode() == "متن ایمیل"
    assert message["Date"] and message["Message-ID"]
    options = {name: value for call in mail_server if call[0] == "options" for name, value in call[1].items()}
    assert options["timeout"]  # the app does not wait forever
    assert options["context"].check_hostname  # a false mail server never gets the password


def test_a_broken_mail_server_does_not_stop_the_app(monkeypatch, customer, decide):
    def broken(*args, **options):
        raise OSError("mail server is down")
    monkeypatch.setattr(settings, "SMTP_EMAIL", "doors@inwinn.test")
    monkeypatch.setattr(smtplib, "SMTP_SSL", broken)
    monkeypatch.setattr(smtplib, "SMTP", broken)
    assert decide(customer.send_request(), "approved").status_code == 200


def test_a_slow_email_does_not_freeze_the_site(monkeypatch, customer):
    def slow(*args):
        time.sleep(1)
    monkeypatch.setattr("app.routers.auth.send_automated_email", slow)

    async def visit():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app), base_url="http://test") as client:
            slow_page = asyncio.create_task(client.post("/api/auth/forgot-password", json={"email": customer.email}))
            start = time.monotonic()
            await asyncio.sleep(0.1)  # the email is on its way, now somebody else visits
            await client.get("/")
            waited = time.monotonic() - start
            await slow_page
            return waited

    assert asyncio.run(visit()) < 0.5


def test_inwinn_gets_an_email_for_every_new_request(monkeypatch, customer, emails):
    customer.send_request()
    assert emails() == []  # no address in the settings
    monkeypatch.setattr(settings, "REQUESTS_EMAIL", "office@inwinn.test")
    request = customer.send_request(name="برج دبي")
    [(to, subject, text)] = emails()
    assert (to, subject) == ("office@inwinn.test", f"New request: #{request['id']}")
    for expected in ("برج دبي", "Doors & Co", "+971501234567", "D3 Woven, Walnut", "http://frontend.test/admin"):
        assert expected in text
    customer.put(f"/api/projects/{request['id']}", json={"quantity": 5})
    assert emails() == []
