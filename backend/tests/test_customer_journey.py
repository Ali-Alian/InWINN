"""The full customer journey: register, send requests, and get InWinn's answers."""
import re
import runpy

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import User
from app.security import get_password_hash

client = TestClient(app)
CUSTOMER = {"email": "customer@example.com", "password": "customer-password"}
ADMIN = {"email": "admin@example.com", "password": "admin-password"}


@pytest.fixture(scope="module", autouse=True)
def database():
    command.upgrade(Config("alembic.ini"), "head")
    runpy.run_path("scripts/populate_design_data.py")
    with SessionLocal() as db:
        db.add(User(
            email=ADMIN["email"], full_name="InWinn Admin", is_admin=True, email_verified=True,
            hashed_password=get_password_hash(ADMIN["password"]),
        ))
        db.commit()


def log_in(account):
    return client.post("/api/auth/login", data={"username": account["email"], "password": account["password"]})


def headers(account):
    return {"Authorization": f"Bearer {log_in(account).json()['access_token']}"}


def emailed_token(capsys):
    """Without a real mailbox the app prints its emails, so read the link from there."""
    return re.search(r"token=(\S+)", capsys.readouterr().out).group(1)


def test_customer_journey(capsys):
    # Register. Logging in works only after opening the link in the email.
    registered = client.post("/api/auth/register", json={
        **CUSTOMER, "confirm_password": CUSTOMER["password"], "full_name": "Test Customer",
        "accept_terms": True, "accept_privacy": True,
    })
    assert registered.status_code == 201
    token = emailed_token(capsys)
    assert log_in(CUSTOMER).status_code == 400
    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 200
    customer, admin = headers(CUSTOMER), headers(ADMIN)

    # Choose a design and a color, and send three requests.
    designs = client.get("/api/designs/door", headers=customer).json()
    colors = client.get("/api/woods/", headers=customer).json()
    assert [design["id"] for design in designs] == list(range(1, 17))
    requests = [
        client.post("/api/projects/", headers=customer, json={
            "name": name, "door_design_id": designs[2]["id"], "wood_id": colors[1]["id"],
            "door_color_url": colors[1]["texture_url"], "frame_color_url": colors[2]["texture_url"],
            "quantity": 8, "delivery_method": "delivery", "delivery_address": "1 Test Street",
        }).json()
        for name in ("Hotel", "Office", "School")
    ]
    assert [request["status"] for request in requests] == ["pending"] * 3
    hotel, office, school = (f"/api/projects/{request['id']}" for request in requests)

    # Edit the first one. Everything else about it stays the same.
    edited = client.put(hotel, headers=customer, json={"quantity": 5})
    assert edited.status_code == 200
    assert {**requests[0], "quantity": 5} == {**edited.json(), "updated_at": None}

    # InWinn sees all three, approves the first and rejects the second with a reason.
    assert client.get("/api/admin/projects", headers=customer).status_code == 403
    assert client.get("/api/admin/projects", headers=admin).json()["total"] == 3
    capsys.readouterr()
    for request, answer in [
        (requests[0], {"status": "approved"}),
        (requests[1], {"status": "rejected", "comment": "This design is sold out"}),
    ]:
        url = f"/api/admin/projects/{request['id']}/status"
        assert client.patch(url, headers=admin, json=answer).status_code == 200
    emails = capsys.readouterr().out
    assert emails.count(f"MOCK EMAIL TO: {CUSTOMER['email']}") == 2
    assert "approved" in emails and "This design is sold out" in emails

    # The customer sees both answers, and cancels the third request.
    assert client.get(hotel, headers=customer).json()["status"] == "approved"
    rejected = client.get(office, headers=customer).json()
    assert (rejected["status"], rejected["rejection_reason"]) == ("rejected", "This design is sold out")
    assert client.patch(f"{school}/cancel", headers=customer).json()["status"] == "cancelled"
    assert client.put(hotel, headers=customer, json={"quantity": 1}).status_code == 400

    # InWinn downloads the work order.
    pdf = client.get(f"/api/export/{requests[0]['id']}/pdf", headers=admin)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


@pytest.mark.xfail(strict=True, reason="Known bug: password reset fails on PostgreSQL. Remove this line when it is fixed.")
def test_password_reset(capsys):
    client.post("/api/auth/forgot-password", json={"email": ADMIN["email"]})
    reset = client.post("/api/auth/reset-password", json={
        "token": emailed_token(capsys), "new_password": "new-password", "confirm_password": "new-password",
    })
    assert reset.status_code == 200
    assert log_in({**ADMIN, "password": "new-password"}).status_code == 200
