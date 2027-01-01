"""What a customer can do with requests (in the code and the API: projects)."""
import pytest

from helpers import known_bug

FULL = {
    "name": "برج دبي", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
    "quantity": 8, "delivery_method": "delivery", "delivery_address": "1 Test Street",
    "door_design_id": 16, "wood_id": 1, "door_color_url": "/design/colors/Wood1.jpg", "frame_color_url": "#212121",
    "door_width": 0.9, "door_height": 2.1, "door_thickness": 0.05, "frame_thickness": 0.12, "frame_design_id": 1,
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


def test_a_request_needs_a_name(customer):
    assert customer.post("/api/projects/", json={}).status_code == 422


def test_an_empty_name_becomes_the_company_name(customer):
    assert customer.send_request(name="  ", company_name="Doors & Co")["name"] == "Doors & Co - Door Design"


@known_bug("without a name and a company the request is called \"None - Door Design\"")
def test_an_empty_name_without_a_company(customer):
    assert "None" not in customer.send_request(name="")["name"]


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
    refused = customer.post("/api/projects/", json={"name": "Number 11"})
    assert (refused.status_code, refused.json()["detail"]) == (400, "Maximum 10 projects allowed per user.")

    assert customer.delete(f"/api/projects/{requests[0]['id']}").status_code == 204
    customer.send_request(name="There is room again")


# Edit

def test_edit_a_request(customer):
    request = customer.send_request(**FULL)
    changes = {"name": "New name", "quantity": 5, "door_design_id": 1, "delivery_method": "pickup"}
    edited = customer.put(f"/api/projects/{request['id']}", json=changes)
    assert edited.status_code == 200
    assert {**edited.json(), "updated_at": None} == {**request, **changes}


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


# Delete

def test_delete_a_pending_request(customer):
    request = customer.send_request()
    assert customer.delete(f"/api/projects/{request['id']}").status_code == 204
    assert customer.get("/api/projects/").json() == []


@known_bug("a customer can permanently delete an approved request")
def test_inwinn_keeps_an_approved_request_that_the_customer_deletes(customer, decide, stored):
    request = customer.send_request()
    decide(request, "approved")
    customer.delete(f"/api/projects/{request['id']}")
    assert stored(request) is not None


# Values that make no sense. The form stops them, but the server must do so too.

WRONG_VALUES = [
    ("quantity", -5), ("quantity", 0), ("quantity", 11), ("quantity", 500),
    ("door_width", 99), ("door_width", 0), ("door_height", -2), ("door_thickness", 3),
    ("delivery_method", "by airplane"),
]


@known_bug("the API accepts impossible numbers and words")
@pytest.mark.parametrize("field, value", WRONG_VALUES)
def test_a_new_request_refuses(customer, field, value):
    assert customer.post("/api/projects/", json={"name": "Hotel", field: value}).status_code in (400, 422)


@known_bug("the API accepts impossible numbers and words")
@pytest.mark.parametrize("field, value", WRONG_VALUES)
def test_an_edited_request_refuses(customer, field, value):
    request = customer.send_request()
    assert customer.put(f"/api/projects/{request['id']}", json={field: value}).status_code in (400, 422)


@pytest.mark.parametrize("field", ["quantity", "door_width", "door_design_id"])
def test_a_number_cannot_be_a_word(customer, field):
    assert customer.post("/api/projects/", json={"name": "Hotel", field: "many"}).status_code == 422


@known_bug("a design or color that does not exist crashes the server")
@pytest.mark.parametrize("field", ["door_design_id", "wood_id"])
def test_a_design_or_color_must_exist(customer, field):
    assert customer.post("/api/projects/", json={"name": "Hotel", field: 9999}).status_code in (400, 404, 422)


@known_bug("a very long name crashes the server")
def test_a_very_long_name(customer):
    assert customer.post("/api/projects/", json={"name": "x" * 300}).status_code in (201, 400, 422)
