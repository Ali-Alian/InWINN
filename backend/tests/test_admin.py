"""What InWinn can do in the admin panel."""
import pytest

from app.models import User


def test_statistics(admin, new_account):
    before = admin.get("/api/admin/stats").json()
    customer = new_account()
    new_account(is_active=False)
    customer.send_request()
    after = admin.get("/api/admin/stats").json()
    changed = {key: after[key] - before[key] for key in after if after[key] != before[key]}
    assert changed == {"total_users": 2, "active_users": 1, "total_projects": 1}
    assert after["total_door_designs"] >= 17 and after["total_woods"] > 0


# Requests

def test_all_requests_newest_first(admin, new_account):
    first, second = new_account(), new_account()
    first.send_request(name="Older")
    second.send_request(name="Newer")
    page = admin.get("/api/admin/projects", params={"limit": 2}).json()
    assert [(item["name"], item["user_email"], item["user_name"]) for item in page["items"]] == [
        ("Newer", second.email, second.full_name), ("Older", first.email, first.full_name),
    ]


def test_pages(admin, customer):
    for number in range(5):
        customer.send_request(name=f"Page {number}")
    pages = [admin.get("/api/admin/projects", params={"skip": skip, "limit": 2}).json() for skip in (0, 2)]
    assert [item["name"] for page in pages for item in page["items"]] == ["Page 4", "Page 3", "Page 2", "Page 1"]
    assert pages[0]["total"] == pages[1]["total"] >= 5
    assert len(admin.get("/api/admin/projects").json()["items"]) <= 20


def test_requests_by_status(admin, customer, decide):
    requests = {status: customer.send_request(name=status) for status in ("pending", "approved", "rejected", "cancelled")}
    decide(requests["approved"], "approved")
    decide(requests["rejected"], "rejected", "Because")
    customer.patch(f"/api/projects/{requests['cancelled']['id']}/cancel")
    for status, request in requests.items():
        page = admin.get("/api/admin/projects", params={"status": status, "limit": 100}).json()
        assert page["items"][0]["id"] == request["id"]
        assert {item["status"] for item in page["items"]} == {status}
    assert admin.get("/api/admin/projects", params={"status": "banana"}).status_code == 422


def test_the_list_has_names_for_designs_and_colors(admin, customer):
    customer.send_request(door_design_id=7)
    [item] = admin.get("/api/admin/projects", params={"limit": 1}).json()["items"]
    assert (item["door_design_name"], item["door_color_name"], item["frame_color_name"]) == ("D7 Capsule", "Walnut", "Black (#212121)")


@pytest.mark.parametrize("page", [{"skip": -1}, {"limit": 0}, {"limit": 1000}])
@pytest.mark.parametrize("list_of", ["projects", "users"])
def test_a_page_that_does_not_exist(admin, list_of, page):
    assert admin.get(f"/api/admin/{list_of}", params=page).status_code == 422


def test_approve(customer, decide, emails):
    request = customer.send_request(name="Hotel")
    answer = decide(request, "approved")
    assert answer.status_code == 200 and answer.json()["user_email"] == customer.email

    seen = customer.get(f"/api/projects/{request['id']}").json()
    assert seen["status"] == "approved" and seen["approved_at"]
    [(to, subject, text)] = emails()
    assert (to, subject) == (customer.email, f"Your request #{request['id']}: approved")
    assert customer.full_name in text and "Hotel" in text and "approved for production" in text


def test_reject(customer, decide, emails):
    request = customer.send_request()
    assert decide(request, "rejected", "این طرح موجود نیست").status_code == 200

    seen = customer.get(f"/api/projects/{request['id']}").json()
    assert (seen["status"], seen["rejection_reason"], seen["approved_at"]) == ("rejected", "این طرح موجود نیست", None)
    [(to, _, text)] = emails()
    assert to == customer.email and "rejected" in text and "این طرح موجود نیست" in text


def test_answer_to_a_missing_request(decide):
    assert decide({"id": 999999}, "approved").status_code == 404


def test_reject_needs_a_reason(customer, decide):
    request = customer.send_request()
    for reason in (None, "", "   "):
        answer = decide(request, "rejected", reason)
        assert (answer.status_code, answer.json()["detail"]) == (422, "please write the reason for the customer")
    assert customer.get(f"/api/projects/{request['id']}").json()["status"] == "pending"


@pytest.mark.parametrize("status", ["banana", "", "cancelled", "pending"])
def test_the_answer_is_approved_or_rejected(customer, decide, status):
    assert decide(customer.send_request(), status, "Because").status_code in (400, 422)


def test_a_cancelled_request_cannot_be_approved(customer, decide):
    request = customer.send_request()
    customer.patch(f"/api/projects/{request['id']}/cancel")
    assert decide(request, "approved").status_code in (400, 409)


@pytest.mark.parametrize("first, second", [("approved", "rejected"), ("rejected", "approved")])
def test_an_answer_is_final(customer, decide, first, second):
    request = customer.send_request()
    decide(request, first, "Because")
    assert decide(request, second, "Because").status_code in (400, 409)


# Users

def test_list_of_users(admin, customer):
    answer = admin.get("/api/admin/users")
    assert customer.email in [user["email"] for user in answer.json()["items"]]
    assert "password" not in answer.text and "token" not in answer.text


def test_pages_of_users(admin, new_account):
    newest = [new_account().email for _ in range(3)][::-1]
    pages = [admin.get("/api/admin/users", params={"skip": skip, "limit": 2}).json() for skip in (0, 2)]
    assert [user["email"] for page in pages for user in page["items"]][:3] == newest
    assert pages[0]["total"] >= 4


def test_deactivate_and_activate(admin, customer):
    url = f"/api/admin/users/{customer.id}/toggle-active"
    assert admin.patch(url).json()["is_active"] is False
    assert customer.get("/api/projects/").status_code == 400
    assert admin.patch(url).json()["is_active"] is True
    assert customer.get("/api/projects/").status_code == 200


def test_delete_a_user_without_requests(admin, customer, db):
    assert admin.delete(f"/api/admin/users/{customer.id}").status_code == 204
    assert db.get(User, customer.id) is None
    assert customer.get("/api/auth/me").status_code == 401


def test_delete_a_user_with_requests(admin, customer, stored):
    request = customer.send_request()
    refused = admin.delete(f"/api/admin/users/{customer.id}")
    assert refused.status_code == 400 and "deactivate" in refused.json()["detail"]
    assert stored(request) is not None


def test_an_admin_cannot_remove_another_admin(admin, new_account):
    other = new_account(is_admin=True)
    assert admin.delete(f"/api/admin/users/{other.id}").status_code == 403
    assert admin.patch(f"/api/admin/users/{other.id}/toggle-active").status_code == 403
    assert other.get("/api/admin/stats").status_code == 200
    assert admin.patch(f"/api/admin/users/{admin.id}/toggle-active").status_code == 403  # nor lock themselves out


def test_a_missing_user(admin):
    assert admin.delete("/api/admin/users/999999").status_code == 404
    assert admin.patch("/api/admin/users/999999/toggle-active").status_code == 404
