"""Shared setup for all backend tests.

The tests get their own database, so they never touch your local requests.
Emails are printed instead of sent, and the real mailbox is out of reach.
"""
import os
import re
import runpy
import smtplib

import pytest
from sqlalchemy import create_engine, make_url, text

from helpers import DOOR, PASSWORD, numbers

local = make_url(os.environ["DATABASE_URL"])

with create_engine(local, isolation_level="AUTOCOMMIT").connect() as connection:
    connection.execute(text("DROP DATABASE IF EXISTS door_designer_test WITH (FORCE)"))
    connection.execute(text("CREATE DATABASE door_designer_test"))

# These win over backend/.env
os.environ.update({
    "DATABASE_URL": local.set(database="door_designer_test").render_as_string(hide_password=False),
    "SECRET_KEY": "only-for-the-tests-never-for-the-live-server",
    "SMTP_EMAIL": "test@example.com",  # emails are printed, not sent
    "SMTP_PASSWORD": "not-a-password",
    "SMTP_SERVER": "mail.invalid",
    "FRONTEND_URL": "http://frontend.test",
    "EMAIL_VERIFICATION": "true",  # as on the live server
    "REQUESTS_EMAIL": "",  # the tests that need it switch it on
})

from alembic import command  # noqa: E402, the settings above must come first
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Project, User  # noqa: E402
from app.security import create_access_token, get_password_hash  # noqa: E402

PASSWORD_HASH = get_password_hash(PASSWORD)


@pytest.fixture(scope="session", autouse=True)
def database():
    command.upgrade(Config("alembic.ini"), "head")
    runpy.run_path("scripts/populate_design_data.py")


@pytest.fixture(autouse=True)
def no_real_mailbox(monkeypatch):
    """Second lock: even if the settings were wrong, no test could reach a mail server."""
    def refuse(*args, **kwargs):
        raise AssertionError("A test tried to send a real email")
    monkeypatch.setattr(smtplib, "SMTP", refuse)
    monkeypatch.setattr(smtplib, "SMTP_SSL", refuse)


@pytest.fixture
def db():
    with SessionLocal() as session:
        yield session


@pytest.fixture
def client():
    """Visits the API. A crash becomes a 500 answer, as it does for a real visitor."""
    return TestClient(app, raise_server_exceptions=False)


class Account(TestClient):
    """Somebody who is logged in: customer.get("/api/projects/")"""

    def __init__(self, **fields):
        number = next(numbers)
        fields = {"email": f"user{number}@example.com", "full_name": f"User {number}", "email_verified": True, **fields}
        with SessionLocal() as session:
            user = User(hashed_password=PASSWORD_HASH, **fields)
            session.add(user)
            session.commit()
            self.id, self.email, self.full_name = user.id, user.email, user.full_name
            token = create_access_token(user)
        super().__init__(app, raise_server_exceptions=False, headers={"Authorization": f"Bearer {token}"})

    def send_request(self, **fields):
        answer = self.post("/api/projects/", json={**DOOR, **fields})
        assert answer.status_code == 201, answer.text
        return answer.json()


@pytest.fixture
def new_account():
    """Makes as many accounts as a test needs: new_account(is_admin=True)"""
    return Account


@pytest.fixture
def customer():
    return Account()


@pytest.fixture
def admin():
    return Account(is_admin=True, full_name="InWinn Admin")


@pytest.fixture
def decide(admin):
    """InWinn's answer to a request: decide(request, "approved")"""
    def decide(request, status, comment=None):
        return admin.patch(f"/api/admin/projects/{request['id']}/status", json={"status": status, "comment": comment})
    return decide


@pytest.fixture
def emails(capsys):
    """The emails sent since the last call, as a list of (to, subject, text)."""
    def read():
        printed = capsys.readouterr().out
        return re.findall(r"MOCK EMAIL TO: ([^\n]*)\nSUBJECT: ([^\n]*)\nBODY:\n(.*?)\n\*{40}", printed, re.DOTALL)
    return read


@pytest.fixture
def stored(db):
    """A request as it is in the database, or None if it is gone: stored(request)"""
    def stored(request):
        db.expire_all()
        return db.get(Project, request["id"])
    return stored
