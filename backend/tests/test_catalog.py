"""Colors, door designs, frame designs, and the files behind them."""
import json
import struct
from pathlib import Path

import pytest

from app.models import DoorDesign, FrameDesign, Model3D, Wood

CATALOG = [
    ("/api/woods/", Wood, {"name": "Test color", "texture_url": "#123456"}),
    ("/api/designs/door", DoorDesign, {"name": "Test door", "design_url": "/design/test.webp"}),
    ("/api/designs/frame", FrameDesign, {"name": "Test frame", "design_url": None}),
    ("/api/models/", Model3D, {"name": "Test model", "model_url": "/design/test.glb"}),
]


@pytest.mark.parametrize("url, table, new", CATALOG)
def test_add_and_hide(admin, customer, db, url, table, new):
    added = admin.post(url, json=new)
    assert added.status_code in (200, 201)
    assert added.json() | new == added.json()
    assert added.json() in customer.get(url).json()

    db.get(table, added.json()["id"]).is_active = False
    db.commit()
    assert added.json()["id"] not in [item["id"] for item in customer.get(url).json()]

    db.delete(db.get(table, added.json()["id"]))  # other tests see the catalog as it was
    db.commit()


@pytest.mark.parametrize("url, table, new", CATALOG)
def test_a_name_is_needed(admin, url, table, new):
    assert admin.post(url, json={**new, "name": None}).status_code == 422


def test_delete_a_color(admin, customer):
    color = admin.post("/api/woods/", json={"name": "Old color", "texture_url": "#654321"}).json()
    assert admin.delete(f"/api/woods/{color['id']}").status_code == 204
    assert color not in customer.get("/api/woods/").json()
    assert admin.delete(f"/api/woods/{color['id']}").status_code == 404


def test_delete_a_color_in_use(admin, customer, db):
    color = admin.post("/api/woods/", json={"name": "Used color", "texture_url": "#ABCDEF"}).json()
    request = customer.send_request(door_color_url="#ABCDEF")
    assert request["wood_id"] == color["id"]
    assert admin.delete(f"/api/woods/{color['id']}").status_code == 204
    assert customer.get(f"/api/projects/{request['id']}").json() == request
    [listed] = [item for item in admin.get("/api/admin/projects").json()["items"] if item["id"] == request["id"]]
    assert listed["door_color_name"] == "Used color (#ABCDEF)"


@pytest.mark.parametrize("color", ["red", "#12345", "https://example.com/wood.jpg", ""])
def test_a_color_is_a_code_or_one_of_our_photos(admin, color):
    assert admin.post("/api/woods/", json={"name": "Wrong", "texture_url": color}).status_code == 422


def test_all_17_designs_are_in_the_catalog(customer):
    names = {design["id"]: design["name"] for design in customer.get("/api/designs/door").json()}
    assert all(names[number].startswith(f"D{number} ") for number in range(1, 18))  # the number in the name is the number in the 3D model


def test_wood_comes_before_plain_colors(customer):
    colors = [color["texture_url"] for color in customer.get("/api/woods/").json()]
    photos = [color for color in colors if color.startswith("/")]
    assert len(photos) >= 10 and colors[:len(photos)] == photos


def test_every_color_picture_exists(client, customer):
    pictures = [color["texture_url"] for color in customer.get("/api/woods/").json() if color["texture_url"].startswith("/")]
    assert pictures
    for picture in pictures:
        answer = client.get(picture)
        assert answer.status_code == 200 and answer.headers["content-type"].startswith("image/"), picture


def test_browsers_check_for_a_new_version_of_the_original_files(client):
    assert client.get("/design/colors/Wood1.jpg").headers["cache-control"] == "no-cache"


def test_missing_files_and_private_files(client):
    assert client.get("/design/missing.jpg").status_code == 404
    assert client.get("/design/..%2f.env").status_code == 404
    assert client.get("/design/%2e%2e/app/config.py").status_code == 404


def parts_in(file):
    with Path(file).open("rb") as opened:
        size = struct.unpack("<12xI4x", opened.read(20))[0]
        return {node.get("name") for node in json.loads(opened.read(size))["nodes"]}


def test_the_3d_files_have_all_17_doors_with_frame_and_handle():
    parts = {"frame", "frame_2", "top_hinges", "center_hinges", "bottom_hinges", "door_handel"}
    assert parts | {f"d_{number}" for number in range(1, 17)} <= parts_in("design/new_set.glb")
    assert {"d_17", "d17_frame", "d17_handle"} <= parts_in("design/doors/door_17.glb")
