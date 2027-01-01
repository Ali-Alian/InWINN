"""Accounts: register, confirm the email, log in, change the profile, reset the password."""
import re
import time
from datetime import timedelta

import jwt
import pytest

from app.config import settings
from app.models import Project, User
from app.security import create_access_token
from helpers import PASSWORD, numbers


def form(**changes):
    return {
        "email": f"new{next(numbers)}@example.com", "full_name": "New Customer", "phone_number": "+971501234567",
        "password": PASSWORD, "confirm_password": PASSWORD, "accept_terms": True, "accept_privacy": True, **changes,
    }


def log_in(client, email, password=PASSWORD):
    return client.post("/api/auth/login", data={"username": email, "password": password})


def token_in(email):
    return re.search(r"token=(\S+)", email[2]).group(1)


# Register

def test_register(client, emails, db):
    data = form()
    answer = client.post("/api/auth/register", json=data)
    assert answer.status_code == 201
    assert answer.json()["email"] == data["email"]
    assert "password" not in answer.text

    [(to, subject, text)] = emails()
    assert (to, subject) == (data["email"], "Verify Your Account")
    assert "http://frontend.test/verify-email?token=" in text

    user = db.query(User).filter_by(email=data["email"]).one()
    assert (user.full_name, user.phone_number) == ("New Customer", "+971501234567")
    assert user.hashed_password != PASSWORD and not user.email_verified and not user.is_admin


def test_nobody_can_register_as_admin(client):
    answer = client.post("/api/auth/register", json=form(is_admin=True, is_active=False, email_verified=True))
    assert answer.json()["is_admin"] is False and answer.json()["is_active"] is True
    assert log_in(client, answer.json()["email"]).status_code == 403  # the email is still not confirmed


@pytest.mark.parametrize("changes, message", [
    ({"confirm_password": "something else"}, "Passwords do not match"),
    ({"accept_terms": False}, "You must accept terms and conditions"),
    ({"accept_privacy": False}, "You must accept terms and conditions"),
])
def test_register_refuses(client, emails, changes, message):
    answer = client.post("/api/auth/register", json=form(**changes))
    assert (answer.status_code, answer.json()["detail"]) == (400, message)
    assert emails() == []


def test_register_refuses_an_email_that_is_taken(client, customer):
    answer = client.post("/api/auth/register", json=form(email=customer.email))
    assert (answer.status_code, answer.json()["detail"]) == (400, "Email already registered")


@pytest.mark.parametrize("field", ["email", "full_name", "password", "confirm_password", "accept_terms", "accept_privacy"])
def test_register_needs(client, field):
    data = form()
    del data[field]
    assert client.post("/api/auth/register", json=data).status_code == 422


@pytest.mark.parametrize("email", ["", "nobody", "nobody@", "@example.com", "a b@example.com"])
def test_register_refuses_a_wrong_email(client, email):
    assert client.post("/api/auth/register", json=form(email=email)).status_code == 422


def test_register_works_when_the_email_cannot_be_sent(client, monkeypatch):
    def broken(*args):
        raise OSError("mail server is down")
    monkeypatch.setattr("app.routers.auth.send_automated_email", broken)
    assert client.post("/api/auth/register", json=form()).status_code == 201


def test_register_refuses_a_short_password(client):
    assert client.post("/api/auth/register", json=form(password="a", confirm_password="a")).status_code in (400, 422)


def test_register_with_a_long_phone_number(client):
    answer = client.post("/api/auth/register", json=form(phone_number="+971 50 123 4567 extension 89"))
    assert (answer.status_code, answer.json()["detail"]) == (422, "phone number: String should have at most 20 characters")


# Confirm the email

def test_confirm_the_email(client, emails):
    data = form()
    client.post("/api/auth/register", json=data)
    token = token_in(emails()[0])

    refused = log_in(client, data["email"])
    assert refused.status_code == 403 and "verify your email" in refused.json()["detail"]

    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 200
    assert log_in(client, data["email"]).status_code == 200
    assert client.post("/api/auth/verify-email", json={"token": token}).status_code == 400  # works only once


def test_confirm_refuses_a_wrong_link(client):
    answer = client.post("/api/auth/verify-email", json={"token": "wrong"})
    assert (answer.status_code, answer.json()["detail"]) == (400, "Invalid verification token")


def test_local_start_skips_the_confirmation(client, new_account, monkeypatch):
    account = new_account(email_verified=False)
    assert log_in(client, account.email).status_code == 403
    monkeypatch.setattr(settings, "EMAIL_VERIFICATION", False)
    assert log_in(client, account.email).status_code == 200


def test_send_the_confirmation_again(client, emails):
    data = form()
    client.post("/api/auth/register", json=data)
    first = token_in(emails()[0])
    again = client.post("/api/auth/resend-verification", json={"email": data["email"]})
    [(to, subject, text)] = emails()
    assert (again.status_code, to, subject) == (200, data["email"], "Verify Your Account")
    assert token_in((to, subject, text)) == first  # so the first email works too, if it arrives late
    assert client.post("/api/auth/verify-email", json={"token": first}).status_code == 200

    verified = client.post("/api/auth/resend-verification", json={"email": data["email"]})
    unknown = client.post("/api/auth/resend-verification", json={"email": "nobody@example.com"})
    assert emails() == [] and verified.json() == unknown.json() == again.json()


@pytest.mark.parametrize("page", ["resend-verification", "forgot-password"])
def test_nobody_can_flood_a_mailbox(client, new_account, emails, page):
    account = new_account(email_verified=False)
    for _ in range(8):
        assert client.post(f"/api/auth/{page}", json={"email": account.email}).status_code == 200
    assert len(emails()) == 5


# Log in

def test_log_in(client, customer):
    answer = log_in(client, customer.email)
    assert answer.status_code == 200 and answer.json()["token_type"] == "bearer"
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {answer.json()['access_token']}"})
    assert me.json()["email"] == customer.email


def test_log_in_does_not_tell_which_emails_have_an_account(client, customer):
    wrong_password = log_in(client, customer.email, "wrong")
    no_account = log_in(client, "nobody@example.com")
    assert wrong_password.status_code == no_account.status_code == 401
    assert wrong_password.json() == no_account.json()


def test_a_deactivated_customer_cannot_log_in(client, new_account):
    answer = log_in(client, new_account(is_active=False).email)
    assert (answer.status_code, answer.json()["detail"]) == (400, "Inactive user")


def test_log_in_stops_password_guessing(client, customer):
    assert 429 in [log_in(client, customer.email, f"guess {number}").status_code for number in range(15)]


def test_log_in_ignores_capital_letters_in_the_email(client, customer):
    assert log_in(client, customer.email.replace("user", "User")).status_code == 200


def test_one_account_for_every_way_to_write_the_email(client, customer, emails):
    written = customer.email.upper()
    assert client.post("/api/auth/register", json=form(email=written)).json()["detail"] == "Email already registered"
    client.post("/api/auth/forgot-password", json={"email": written})
    assert emails()[0][0] == customer.email


def test_an_older_account_with_capital_letters_still_works(client, new_account):
    old = new_account(email="Old.Customer@example.com")
    assert log_in(client, "Old.Customer@example.com").status_code == 200
    assert log_in(client, "old.customer@example.com").status_code == 200
    assert old.get("/api/auth/me").json()["email"] == "Old.Customer@example.com"


def test_a_strange_login_request_does_not_freeze_the_site(client):
    """With python-multipart 0.0.6 this one request stopped the whole site for 20 seconds."""
    start = time.monotonic()
    client.post("/api/auth/login", content=b"a=1", headers={"Content-Type": 'application/x-www-form-urlencoded; !="' + "\\" * 40})
    assert time.monotonic() - start < 2


def test_password_guessing_stops_only_this_account(client, customer, new_account, emails):
    for number in range(10):
        assert log_in(client, customer.email, f"guess {number}").status_code == 401
    assert log_in(client, customer.email).status_code == 429  # even with the right password
    assert log_in(client, new_account().email).status_code == 200
    reset(client, ask_for_reset(client, emails, customer))
    assert log_in(client, customer.email, "new-password").status_code == 200  # a new password helps


# The login token

def me(client, token):
    return client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code


def test_login_ends(client, customer, db):
    user = db.get(User, customer.id)
    assert me(client, create_access_token(user, timedelta(minutes=1))) == 200
    assert me(client, create_access_token(user, timedelta(minutes=-1))) == 401


def test_a_false_login_token_is_refused(client, customer, db, monkeypatch):
    user = db.get(User, customer.id)
    assert me(client, "nonsense") == 401
    assert me(client, create_access_token(User(email="nobody@example.com", hashed_password=user.hashed_password))) == 401
    assert me(client, create_access_token(User(email=customer.email, hashed_password="of somebody else"))) == 401
    for incomplete in ({}, {"sub": customer.email}):
        assert me(client, jwt.encode(incomplete, settings.SECRET_KEY, algorithm="HS256")) == 401
    assert me(client, jwt.encode({"sub": customer.email}, "", algorithm="none")) == 401
    monkeypatch.setattr(settings, "SECRET_KEY", "the key of an attacker who knows everything else")
    forged = create_access_token(user)
    monkeypatch.undo()
    assert me(client, forged) == 401


def test_a_new_password_ends_the_login_on_every_device(client, customer, emails):
    assert customer.get("/api/auth/me").status_code == 200
    reset(client, ask_for_reset(client, emails, customer))
    assert customer.get("/api/auth/me").status_code == 401
    assert log_in(client, customer.email, "new-password").status_code == 200


def test_deactivating_ends_a_running_login(customer, admin):
    assert customer.get("/api/auth/me").status_code == 200
    admin.patch(f"/api/admin/users/{customer.id}/toggle-active")
    assert customer.get("/api/auth/me").status_code == 400
    assert customer.get("/api/projects/").status_code == 400


# Profile

def test_change_the_profile(customer):
    profile = {
        "full_name": "علي رضا", "phone_number": "+98 912 000 0000",
        "company_name": "Doors & Co", "default_delivery_address": "1 Test Street\nDubai",
    }
    answer = customer.put("/api/auth/me", json=profile)
    assert answer.status_code == 200
    assert customer.get("/api/auth/me").json() == answer.json()
    assert {key: answer.json()[key] for key in profile} == profile


def test_the_profile_cannot_change_the_email_or_make_an_admin(customer):
    customer.put("/api/auth/me", json={"full_name": "New", "email": "other@example.com", "is_admin": True})
    after = customer.get("/api/auth/me").json()
    assert (after["email"], after["is_admin"]) == (customer.email, False)


def test_the_profile_needs_a_name(customer):
    assert customer.put("/api/auth/me", json={"phone_number": "1"}).status_code == 422


def test_the_profile_with_a_long_phone_number(customer):
    answer = customer.put("/api/auth/me", json={"full_name": "New", "phone_number": "1" * 21})
    assert answer.status_code in (200, 400, 422)


# Reset the password

def ask_for_reset(client, emails, account):
    answer = client.post("/api/auth/forgot-password", json={"email": account.email})
    assert answer.status_code == 200
    [(to, subject, text)] = emails()
    assert (to, subject) == (account.email, "Password Reset Request")
    assert "http://frontend.test/reset-password?token=" in text
    return token_in((to, subject, text))


def reset(client, token, password="new-password", repeat="new-password"):
    return client.post("/api/auth/reset-password", json={
        "token": token, "new_password": password, "confirm_password": repeat,
    })


def test_forgot_password_does_not_tell_which_emails_have_an_account(client, customer, emails):
    known = client.post("/api/auth/forgot-password", json={"email": customer.email})
    assert len(emails()) == 1
    unknown = client.post("/api/auth/forgot-password", json={"email": "nobody@example.com"})
    assert emails() == []
    assert (known.status_code, known.json()) == (unknown.status_code, unknown.json())


def test_forgot_password_works_when_the_email_cannot_be_sent(client, customer, monkeypatch):
    def broken(*args):
        raise OSError("mail server is down")
    monkeypatch.setattr("app.routers.auth.send_automated_email", broken)
    assert client.post("/api/auth/forgot-password", json={"email": customer.email}).status_code == 200


def test_reset_refuses_a_wrong_link(client):
    answer = reset(client, "wrong")
    assert (answer.status_code, answer.json()["detail"]) == (400, "Invalid or expired reset token")


def test_reset_the_password(client, customer, emails):
    token = ask_for_reset(client, emails, customer)
    assert reset(client, token).status_code == 200
    assert log_in(client, customer.email, "new-password").status_code == 200
    assert log_in(client, customer.email).status_code == 401  # the old password
    assert reset(client, token).status_code == 400  # the link works only once


def test_reset_needs_the_same_password_twice(client, customer, emails):
    answer = reset(client, ask_for_reset(client, emails, customer), repeat="something else")
    assert answer.status_code == 400
    assert answer.json()["detail"] == "Passwords do not match"


def test_reset_link_ends_after_an_hour(client, customer, emails, db):
    token = ask_for_reset(client, emails, customer)
    user = db.get(User, customer.id)
    user.reset_token_expires -= timedelta(hours=1, minutes=1)
    db.commit()
    assert reset(client, token).status_code == 400


# Delete the account

def delete_account(account, password=PASSWORD):
    return account.post("/api/auth/delete-account", json={"password": password})


def test_delete_the_account(client, customer, decide, db):
    customer.send_request()
    decide(customer.send_request(), "rejected", "Because")
    assert delete_account(customer).status_code == 200
    assert db.get(User, customer.id) is None
    assert db.query(Project).filter_by(user_id=customer.id).count() == 0
    assert customer.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/register", json=form(email=customer.email)).status_code == 201


def test_inwinn_keeps_approved_requests_of_a_deleted_account(client, admin, customer, decide, db):
    customer.put("/api/auth/me", json={"full_name": "New", "phone_number": "123", "company_name": "C", "default_delivery_address": "A"})
    approved, pending = customer.send_request(), customer.send_request()
    decide(approved, "approved")
    assert delete_account(customer).status_code == 200
    assert [request.id for request in db.query(Project).filter_by(user_id=customer.id)] == [approved["id"]]
    user = db.get(User, customer.id)
    assert (user.full_name, user.email, user.is_active) == ("Deleted account", f"deleted-{customer.id}@deleted.invalid", False)
    assert user.phone_number is user.company_name is user.default_delivery_address is None
    assert log_in(client, customer.email).status_code == 401
    assert customer.get("/api/auth/me").status_code == 401
    assert admin.get("/api/admin/projects").status_code == admin.get("/api/admin/users").status_code == 200


def test_delete_the_account_needs_the_password(customer, admin):
    assert delete_account(customer, "wrong").status_code == 400
    assert customer.get("/api/auth/me").status_code == 200
    assert delete_account(admin).status_code == 403
