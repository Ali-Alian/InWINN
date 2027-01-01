"""The designer page: the side panel, the request form and the 3D door."""
import json
from io import BytesIO
from pathlib import Path

import pytest
import requests
from PIL import Image, ImageChops
from playwright.sync_api import expect

from conftest import API
from helpers import known_bug

WEB_ASSETS = Path(__file__).parent.parent / "frontend/src/webAssets.json"


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1000, "height": 600}}  # a small 3D view is drawn faster


@pytest.fixture
def designer(page, customer, log_in):
    """Opens the designer, for a new request or for an existing one."""
    def open_designer(request=None):
        log_in(customer)
        page.goto(f"/designer?project={request['id']}" if request else "/designer")
        expect(panel(page)).to_be_visible()
    return open_designer


def panel(page):
    return page.locator(".design-panel")


def choose(page, name):
    panel(page).get_by_text(name, exact=True).click()


def colors(customer):
    """A photo color and two plain colors from the list."""
    woods = customer.api("GET", "/woods/")
    photo = next(wood for wood in woods if wood["texture_url"].startswith("/"))
    return [photo] + [wood for wood in woods if wood["texture_url"].startswith("#")][:2]


def save(page, **form):
    """Opens the request form, fills it in and sends it."""
    page.get_by_role("button", name="Save Project").click()
    form = {"company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567", **form}
    for name, text in form.items():
        page.locator(f".popup-container [name={name}]").fill(text)
    page.locator(".popup-container").get_by_role("button", name="Save Project").click()


# Side panel and request form

def test_every_choice_arrives_at_inwinn(page, customer, designer, dialogs):
    photo, plain, _ = colors(customer)
    designer()
    choose(page, "Design 7")
    choose(page, photo["name"])
    panel(page).get_by_role("button", name="Frame").click()
    choose(page, plain["name"])
    panel(page).get_by_role("slider").fill("0.15")
    page.get_by_role("button", name="Save Project").click()
    page.get_by_label("Delivery", exact=True).check()
    page.get_by_role("button", name="Cancel").click()  # the choices must still be there after closing the form
    page.get_by_role("button", name="Save Project").click()
    page.get_by_label("Delivery", exact=True).check()
    form = {
        "name": "برج دبي", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
        "quantity": "8", "door_width": "0.9", "door_height": "2.1", "door_thickness": "0.05", "delivery_address": "1 Test Street",
    }
    for name, text in form.items():
        page.locator(f".popup-container [name={name}]").fill(text)
    page.locator(".popup-container").get_by_role("button", name="Save Project").click()
    expect(page).to_have_url("/dashboard")
    expect(page.get_by_role("heading", name="برج دبي")).to_be_visible()
    assert dialogs == ["Project saved successfully! Redirecting to dashboard..."]

    [request] = customer.requests()
    expected = {
        **form, "quantity": 8, "door_width": 0.9, "door_height": 2.1, "door_thickness": 0.05, "delivery_method": "delivery",
        "door_design_id": 7, "wood_id": photo["id"], "door_color_url": photo["texture_url"],
        "frame_color_url": plain["texture_url"], "frame_thickness": 0.15, "status": "pending",
    }
    assert {key: request[key] for key in expected} == expected


def test_the_list_of_designs(page, designer):
    designer()
    for number in range(1, 17):
        choose(page, f"Design {number}")
        expect(panel(page).get_by_text(f"Design {number} / 16")).to_be_visible()
        expect(panel(page).locator(".design-item.selected")).to_have_attribute("title", f"Design {number}")


def test_the_arrows_go_round(page, designer):
    designer()
    back, forward = panel(page).get_by_role("button", name="‹"), panel(page).get_by_role("button", name="›")
    back.click()
    expect(panel(page).get_by_text("Design 16 / 16")).to_be_visible()
    forward.click()
    forward.click()
    expect(panel(page).get_by_text("Design 2 / 16")).to_be_visible()


def test_the_chosen_color_is_marked(page, customer, designer):
    designer()
    for color in colors(customer):
        choose(page, color["name"])
        expect(panel(page).locator(".wood-item.selected")).to_have_text(color["name"])
    panel(page).get_by_role("button", name="Frame").click()
    expect(panel(page).locator(".wood-item.selected")).to_have_count(0)  # the frame has its own color
    choose(page, colors(customer)[1]["name"])
    expect(panel(page).locator(".wood-item.selected")).to_have_text(colors(customer)[1]["name"])


def test_the_size_goes_into_the_form(page, designer):
    designer()
    panel(page).get_by_role("button", name="Size").click()
    for index, size in enumerate(["0.9", "2.1", "0.05"]):
        panel(page).get_by_role("spinbutton").nth(index).fill(size)
    page.get_by_role("button", name="Save Project").click()
    for name, size in [("door_width", "0.9"), ("door_height", "2.1"), ("door_thickness", "0.05")]:
        expect(page.locator(f".popup-container [name={name}]")).to_have_value(size)


@pytest.mark.parametrize("field, text", [
    ("company_name", ""), ("client_full_name", ""), ("client_phone", ""), ("quantity", "0"), ("quantity", "11"),
    ("door_width", "0"), ("door_width", "6"), ("door_height", "6"), ("door_thickness", "0.6"),
])
def test_the_form_refuses(page, customer, designer, field, text):
    designer()
    save(page, **{field: text})
    assert page.locator(f".popup-container [name={field}]").evaluate("field => field.matches(':invalid')")
    expect(page.locator(".popup-container")).to_be_visible()
    assert customer.requests() == []


@pytest.mark.parametrize("field, message", [
    ("company_name", "Company name is required"), ("client_full_name", "Client name is required"), ("client_phone", "Phone number is required"),
])
def test_the_form_refuses_only_spaces(page, customer, designer, field, message):
    designer()
    save(page, **{field: "   "})
    expect(page.get_by_text(message)).to_be_visible()
    assert customer.requests() == []


def test_delivery_needs_an_address(page, customer, designer):
    designer()
    page.get_by_role("button", name="Save Project").click()
    expect(page.locator("[name=delivery_address]")).to_have_count(0)
    page.get_by_label("Delivery", exact=True).check()
    save_button = page.locator(".popup-container").get_by_role("button", name="Save Project")
    for name in ("company_name", "client_full_name", "client_phone", "delivery_address"):
        page.locator(f".popup-container [name={name}]").fill("   " if name == "delivery_address" else "Text")
    save_button.click()
    expect(page.get_by_text("Delivery address is required")).to_be_visible()
    assert customer.requests() == []


def test_an_empty_name_becomes_the_company_name(page, customer, designer):
    designer()
    save(page, name="", company_name="Doors & Co")
    expect(page).to_have_url("/dashboard")
    assert customer.requests()[0]["name"] == "Doors & Co Door Design"


@known_bug("every new request starts with the name \"New Door Design\"")
def test_the_name_starts_empty(page, designer):
    designer()
    page.get_by_role("button", name="Save Project").click()
    expect(page.locator(".popup-container [name=name]")).to_have_value("", timeout=3000)


def test_edit_a_request(page, customer, designer, dialogs):
    photo, plain, _ = colors(customer)
    request = customer.send_request(door_design_id=5, wood_id=plain["id"], door_color_url=plain["texture_url"])
    designer(request)
    expect(page.get_by_role("heading", name="Hotel")).to_be_visible()
    expect(panel(page).get_by_text("Design 5 / 16")).to_be_visible()
    expect(panel(page).locator(".wood-item.selected")).to_have_text(plain["name"])
    choose(page, "Design 6")
    save(page, name="Hotel 2")
    expect(page).to_have_url("/dashboard")
    assert dialogs == ["Project updated successfully!"]
    [edited] = customer.requests()
    assert (edited["id"], edited["name"], edited["door_design_id"]) == (request["id"], "Hotel 2", 6)
    assert edited["door_color_url"] == plain["texture_url"]


@known_bug("editing a request opens an empty form, with quantity 1 and pickup")
def test_the_form_shows_the_saved_values(page, customer, designer):
    designer(customer.send_request(quantity=8, delivery_method="delivery", delivery_address="1 Test Street"))
    page.get_by_role("button", name="Save Project").click()
    for name, text in [("company_name", "Doors & Co"), ("quantity", "8"), ("delivery_address", "1 Test Street")]:
        expect(page.locator(f".popup-container [name={name}]")).to_have_value(text, timeout=3000)


def test_a_request_of_somebody_else_does_not_open(page, customer, admin, log_in, dialogs, problems):
    request = admin.requests()[0] if admin.requests() else admin.send_request(name="Not yours")
    log_in(customer)
    page.goto(f"/designer?project={request['id']}")
    expect(page).to_have_url("/dashboard")
    assert dialogs == ["Could not load design data. Returning to dashboard."]
    problems.clear()


def test_a_failed_save_keeps_the_form_open(page, customer, designer, dialogs, problems):
    designer()
    for _ in range(10):
        customer.send_request()  # in another window, so this one does not know that the account is full
    save(page)
    expect(page.locator(".popup-container").get_by_role("button", name="Save Project")).to_be_enabled()
    expect(page.locator(".popup-container [name=company_name]")).to_have_value("Doors & Co")
    assert dialogs == ["Failed to save project: Maximum 10 projects allowed per user."]
    problems.clear()


def test_back_to_the_dashboard(page, customer, designer):
    designer()
    page.get_by_role("button", name="Back to Dashboard").click()
    expect(page).to_have_url("/dashboard")
    assert customer.requests() == []


@known_bug("the style of the login page stretches the buttons on other pages")
def test_the_back_button_is_not_stretched(page, designer):
    designer()
    assert page.get_by_role("button", name="Back to Dashboard").bounding_box()["width"] < 300


# The 3D view. The tests compare pictures of it, so they notice whether the door really changes.

def difference(one, two):
    """How many percent of two pictures are clearly different."""
    gray = ImageChops.difference(one, two).convert("L")
    return 100 * sum(gray.histogram()[12:]) / (gray.width * gray.height)


def picture(page):
    """A picture of the 3D view, without the texts on top, taken when nothing moves or loads any more."""
    page.add_style_tag(content="canvas ~ * { visibility: hidden !important }")
    page.wait_for_load_state("networkidle")
    before = None
    for _ in range(40):
        now = Image.open(BytesIO(page.locator("canvas").screenshot())).convert("RGB")
        if before and difference(before, now) < 0.01:
            return now
        before = now
        page.wait_for_timeout(500)
    raise AssertionError("The 3D view never stands still")


def test_the_door_changes_with_every_choice(page, customer, designer):
    photo, plain, other = colors(customer)
    designer()
    choose(page, plain["name"])
    pictures = {"start": picture(page)}
    choose(page, other["name"])
    pictures["plain color"] = picture(page)
    choose(page, photo["name"])
    pictures["photo color"] = picture(page)
    panel(page).get_by_role("button", name="Frame").click()
    choose(page, plain["name"])
    pictures["frame color"] = picture(page)
    panel(page).get_by_role("button", name="Door").click()
    choose(page, "Design 16")
    pictures["design"] = picture(page)
    expect(page.get_by_text("3D Scene Error")).to_have_count(0)
    names = list(pictures)
    changes = {after: difference(pictures[before], pictures[after]) for before, after in zip(names, names[1:])}
    assert min(changes.values()) > 1, changes


def test_every_design_gives_another_picture(page, designer):
    designer()
    pictures = []
    for number in range(1, 17):
        choose(page, f"Design {number}")
        pictures.append(picture(page))
    for one in range(16):
        for two in range(one):
            assert difference(pictures[one], pictures[two]) > 0.1, f"Design {one + 1} looks like design {two + 1}"


def test_changing_the_color_quickly(page, customer, designer):
    _, plain, _ = colors(customer)
    photo = [color for color in customer.api("GET", "/woods/") if color["texture_url"].startswith("/")][1]  # not loaded yet
    designer()
    choose(page, plain["name"])
    right = picture(page)

    slow = []  # the photo is held back, as on a slow connection
    name = photo["texture_url"].split("/")[-1].split(".")[0]
    page.route(lambda url: f"/{name}." in url, lambda route: slow.append(route))
    choose(page, photo["name"])
    page.wait_for_timeout(500)
    choose(page, plain["name"])
    page.wait_for_timeout(500)
    assert slow, "The photo was not loaded, so this test checked nothing"
    for route in slow:
        route.continue_()
    page.wait_for_timeout(1000)
    assert difference(right, picture(page)) < 1


# Files and loading speed

def test_every_file_of_the_designer_exists():
    """The names are in webAssets.json, which the script in tools/web-assets writes."""
    def names(part):
        return [name for value in part.values() for name in (names(value) if isinstance(value, dict) else [value])]
    files = names(json.loads(WEB_ASSETS.read_text()))
    assert len(files) > 20
    for file in files:
        answer = requests.get(f"{API}/design/web/{file}")
        assert answer.status_code == 200, file
        assert "immutable" in answer.headers["Cache-Control"], file  # browsers keep it


def test_every_design_and_color_has_a_picture(page, designer):
    designer()
    for kind in (".design-item", ".wood-item"):
        pictures = panel(page).locator(f"{kind} img")
        assert pictures.count() > 0
        for picture in pictures.all():
            picture.scroll_into_view_if_needed()  # some pictures wait until they are visible
            expect(picture).to_have_js_property("complete", True)
            assert picture.evaluate("picture => picture.naturalWidth") > 0


def test_the_designer_loads_fast(page, customer, log_in):
    """Counts the downloaded data: under 3 MB on the first visit, almost nothing on the next one."""
    log_in(customer)
    page.unroute_all()  # watching the addresses switches off the memory of the browser
    network = page.context.new_cdp_session(page)
    network.send("Network.enable")
    network.send("Network.clearBrowserCache")
    downloads = []
    network.on("Network.loadingFinished", lambda file: downloads.append(file["encodedDataLength"]))
    megabytes = []
    for _ in range(2):
        downloads.clear()
        page.goto("/designer")
        expect(panel(page)).to_be_visible()
        picture(page)
        megabytes.append(sum(downloads) / 1_000_000)
    assert 0.5 < megabytes[0] < 3 and megabytes[1] < 0.1, megabytes
