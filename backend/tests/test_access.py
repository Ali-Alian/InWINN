"""Who may open what. New routes are checked here automatically."""
import re

import pytest
from fastapi.routing import APIRoute

from app.main import app
from helpers import known_bug

# Everything else needs a login. Add a route here only if strangers may use it.
PUBLIC = {
    "/", "/api/auth/register", "/api/auth/verify-email", "/api/auth/login",
    "/api/auth/forgot-password", "/api/auth/reset-password",
}
ROUTES = [(method, route.path) for route in app.routes if isinstance(route, APIRoute) for method in sorted(route.methods)]
FOR_ADMINS = [(method, path) for method, path in ROUTES if path.startswith("/api/admin/") and "make-first" not in path] + [
    ("POST", "/api/woods/"), ("DELETE", "/api/woods/{wood_id}"),
    ("POST", "/api/designs/door"), ("POST", "/api/designs/frame"), ("POST", "/api/models/"),
]


def address(path):
    return re.sub(r"{\w+}", "1", path)


@pytest.mark.parametrize("method, path", [route for route in ROUTES if route[1] not in PUBLIC])
def test_needs_a_login(client, method, path):
    assert client.request(method, address(path), json={}).status_code == 401


@pytest.mark.parametrize("method, path", FOR_ADMINS)
def test_only_for_admins(customer, method, path):
    assert customer.request(method, address(path), json={"name": "x", "texture_url": "x", "model_url": "x"}).status_code == 403


def test_the_server_answers(client):
    assert client.get("/").json() == {"message": "Door Designer API is running"}


def allowed_website(client, website):
    answer = client.options("/api/auth/login", headers={"Origin": website, "Access-Control-Request-Method": "POST"})
    return answer.headers.get("access-control-allow-origin") == website


def test_our_website_may_use_the_api(client):
    assert allowed_website(client, "http://localhost:5173")


@known_bug("every website on the internet may use the API")
def test_other_websites_may_not_use_the_api(client):
    assert not allowed_website(client, "https://evil.example.com")


@known_bug("the make-first-admin route still exists")
def test_make_first_admin_is_gone(admin):
    assert admin.post("/api/admin/make-first-admin").status_code == 404


def test_make_first_admin_refuses_when_there_is_an_admin(customer, admin):
    """Delete this test together with the route."""
    assert customer.post("/api/admin/make-first-admin").status_code == 403
    assert customer.get("/api/auth/me").json()["is_admin"] is False
