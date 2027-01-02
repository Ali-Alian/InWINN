"""What a customer can do with requests (in the code and the API: projects)."""
import pytest

from app.models import Project, Wood
from helpers import DOOR

FULL = {
    "name": "برج دبي", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
    "quantity": 8, "delivery_method": "delivery", "delivery_address": "1 Test Street",
    "door_design_id": 16, "wood_id": 1, "door_color_url": "/design/colors/white-oak.jpg", "frame_color_url": "#212121",
    "door_width": 0.9, "door_height": 2.1, "door_thickness": 0.05, "frame_thickness": 0.2, "frame_design_id": 1,
}


def test_send_a_request(customer, stored):
    request = customer.send_request(**FULL)
    assert {key: request[key] for key in FULL} == FULL
    assert (request["status"], request["user_id"]) == ("pending", customer.id)
    assert request["approved_at"] is None and request["rejection_reason"] is None
    assert customer.get(f"/api/projects/{request['id']}").json() == request
    assert stored(request).delivery_address == "1 Test Street"


def test_a_customer_cannot_approve_their_own_request(customer):
    request = customer.send_request(status="approved", user_id=1)
    assert (request["status"], request["user_id"]) == ("pending", customer.id)
    edited = customer.put(f"/api/projects/{request['id']}", json={"status": "approved", "user_id": 1}).json()
    assert (edited["status"], edited["user_id"]) == ("pending", customer.id)


@pytest.mark.parametrize("field", ["company_name", "client_full_name", "client_phone", "door_design_id", "door_color_url", "frame_color_url"])
def test_a_request_needs(customer, field):
    for missing in ({}, {field: None}, {field: ""}):
        data = {key: value for key, value in DOOR.items() if key != field} | missing
        assert customer.post("/api/projects/", json=data).status_code in (400, 422)


def test_delivery_needs_an_address(customer):
    answer = customer.post("/api/projects/", json={**DOOR, "delivery_method": "delivery", "delivery_address": "  "})
    assert (answer.status_code, answer.json()["detail"]) == (422, "delivery needs an address")
    request = customer.send_request()
    assert customer.put(f"/api/projects/{request['id']}", json={"delivery_method": "delivery"}).status_code == 422


def test_an_empty_name_becomes_the_company_name(customer):
    request = customer.send_request(name="  ")
    assert request["name"] == "Doors & Co Door Design"
    assert customer.put(f"/api/projects/{request['id']}", json={"name": "", "company_name": "x" * 255}).json()["name"] == "x" * 255


def test_a_new_request_has_a_standard_size(customer):
    request = customer.send_request()
    assert [request[size] for size in ("door_width", "door_height", "door_thickness", "frame_thickness")] == [0.8, 2.1, 0.045, 0.15]


def test_customers_see_only_their_own_requests(customer, new_account):
    other = new_account()
    customer.send_request(name="Mine")
    theirs = other.send_request(name="Theirs")
    assert [request["name"] for request in customer.get("/api/projects/").json()] == ["Mine"]

    url = f"/api/projects/{theirs['id']}"
    assert customer.get(url).status_code == 404
    assert customer.put(url, json={"name": "Stolen"}).status_code == 404
    assert customer.patch(f"{url}/cancel").status_code == 404
    assert customer.delete(url).status_code == 404
    assert other.get(url).json() == theirs


def test_a_missing_request(customer):
    assert customer.get("/api/projects/999999").status_code == 404
    assert customer.get("/api/projects/abc").status_code == 422


def test_10_requests_per_account(customer):
    requests = [customer.send_request() for _ in range(10)]
    refused = customer.post("/api/projects/", json=DOOR)
    assert (refused.status_code, refused.json()["detail"]) == (400, "Maximum 10 requests allowed per account.")

    assert customer.delete(f"/api/projects/{requests[0]['id']}").status_code == 204
    customer.send_request(name="There is room again")


# Edit

def test_edit_a_request(customer):
    request = customer.send_request(**FULL)
    changes = {"name": "New name", "quantity": 5, "door_design_id": 1, "delivery_method": "pickup"}
    edited = customer.put(f"/api/projects/{request['id']}", json=changes)
    assert edited.status_code == 200
    assert {**edited.json(), "updated_at": None} == {**request, **changes, "door_design": {"name": "D1 Column", "name_ar": "D1 عمود", "name_fa": "D1 ستون"}}


@pytest.mark.parametrize("status", ["approved", "rejected", "cancelled"])
def test_only_a_pending_request_can_be_edited_or_cancelled(customer, decide, status):
    request = customer.send_request()
    url = f"/api/projects/{request['id']}"
    if status == "cancelled":
        assert customer.patch(f"{url}/cancel").json()["status"] == "cancelled"
    else:
        decide(request, status, "Because")
    assert customer.put(url, json={"quantity": 1}).status_code == 400
    assert customer.patch(f"{url}/cancel").status_code == 400
    assert customer.get(url).json()["status"] == status
    assert customer.get(url).json()["quantity"] == 2


def test_an_older_request_keeps_what_is_no_longer_offered(customer, db):
    """For example a width of 1.5 m and a color that is hidden now."""
    color = Wood(name="Old", texture_url="/design/colors/old.jpg", is_active=False)
    old = Project(**{**DOOR, "door_color_url": color.texture_url, "door_width": 1.5, "user_id": customer.id})
    db.add_all([color, old])
    db.commit()
    url = f"/api/projects/{old.id}"
    assert customer.put(url, json={**customer.get(url).json(), "quantity": 3}).json()["quantity"] == 3
    assert customer.put(url, json={"door_width": 1.4}).status_code == 400
    edited = customer.put(url, json={"door_color_url": "#FAFAFA", "door_width": 0.9}).json()
    assert db.get(Wood, edited["wood_id"]).name == "White"
    assert customer.put(url, json={"door_color_url": color.texture_url}).status_code == 400


# Delete

def test_delete_a_pending_request(customer, decide, stored):
    request = customer.send_request()
    assert customer.delete(f"/api/projects/{request['id']}").status_code == 204
    assert customer.get("/api/projects/").json() == []
    assert stored(request).status == "cancelled"
    assert decide(request, "approved").status_code == 409


def test_inwinn_keeps_a_request_that_the_customer_deletes(customer, admin, decide):
    request = customer.send_request()
    decide(request, "approved")
    url = f"/api/projects/{request['id']}"
    assert customer.delete(url).status_code == 204
    assert customer.get("/api/projects/").json() == []
    assert customer.get(url).status_code == customer.delete(url).status_code == 404
    assert customer.get(f"/api/export/{request['id']}/pdf").status_code == 403

    approved = admin.get("/api/admin/projects", params={"status": "approved"}).json()["items"]
    assert request["id"] in [item["id"] for item in approved]
    assert admin.get(f"/api/export/{request['id']}/pdf").status_code == 200


# Values that make no sense. The form stops them, but the server must do so too.

WRONG_VALUES = [
    ("quantity", -5), ("quantity", 0), ("quantity", 11), ("quantity", 500),
    ("door_width", 99), ("door_width", 0), ("door_height", -2), ("door_thickness", 3), ("door_width", 0.73), ("frame_thickness", 9),
    ("door_color_url", "#010203"), ("frame_color_url", "https://example.com/x.jpg"), ("name", "a\x00b"),
    ("delivery_method", "by airplane"),
]


@pytest.mark.parametrize("field, value", WRONG_VALUES)
def test_a_new_request_refuses(customer, field, value):
    assert customer.post("/api/projects/", json={**DOOR, field: value}).status_code in (400, 422)


@pytest.mark.parametrize("field, value", WRONG_VALUES)
def test_an_edited_request_refuses(customer, field, value):
    request = customer.send_request()
    assert customer.put(f"/api/projects/{request['id']}", json={field: value}).status_code in (400, 422)


@pytest.mark.parametrize("field", ["quantity", "door_width", "door_design_id"])
def test_a_number_cannot_be_a_word(customer, field):
    assert customer.post("/api/projects/", json={**DOOR, field: "many"}).status_code == 422


@pytest.mark.parametrize("field", ["door_design_id", "frame_design_id", "model_3d_id"])
def test_a_design_or_color_must_exist(customer, field):
    assert customer.post("/api/projects/", json={**DOOR, field: 9999}).status_code in (400, 404, 422)


def test_a_very_long_name(customer):
    assert customer.post("/api/projects/", json={**DOOR, "name": "x" * 300}).status_code == 422
