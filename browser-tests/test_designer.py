"""The designer page: the side panel, the request form and the 3D door."""
import json
from io import BytesIO
from pathlib import Path

import pytest
import requests
from PIL import Image, ImageChops
from playwright.sync_api import expect

from conftest import API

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


def part(page, name):
    """One part of the side panel: Design, Door color or Frame color."""
    return panel(page).get_by_role("group", name=name)


def choose_design(page, number):
    part(page, "Design").locator(".design-item").nth(number - 1).click()


def choose(page, name, where="Door color"):
    part(page, where).get_by_role("button", name=name, exact=True).click()


def chosen(page, where):
    return part(page, where).locator("[aria-pressed=true]")


def colors(customer):
    """A photo color and two plain colors from the list."""
    woods = customer.api("GET", "/woods/")
    photo = next(wood for wood in woods if wood["texture_url"].startswith("/"))
    return [photo] + [wood for wood in woods if wood["texture_url"].startswith("#")][:2]


def open_form(page):
    page.get_by_role("button", name="Continue to request").click()


def save(page, button="Send Request", **form):
    """Opens the request form, fills it in and sends it."""
    open_form(page)
    form = {"company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567", **form}
    for name, text in form.items():
        page.locator(f".modal [name={name}]").fill(text)
    page.locator(".modal").get_by_role("button", name=button).click()


# Side panel and request form

def test_every_choice_arrives_at_inwinn(page, customer, designer):
    photo, plain, _ = colors(customer)
    designer()
    choose_design(page, 7)
    choose(page, photo["name"])
    choose(page, plain["name"], "Frame color")
    open_form(page)
    page.get_by_label("Deliver to an address").check()
    page.get_by_role("button", name="Cancel").click()  # the choices must still be there after closing the form
    open_form(page)
    page.get_by_label("Deliver to an address").check()
    form = {
        "name": "برج دبي", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
        "quantity": "8", "delivery_address": "1 Test Street",
    }
    for name, text in form.items():
        page.locator(f".modal [name={name}]").fill(text)
    for label, size in [("Width", "90 cm"), ("Height", "220 cm"), ("Thickness", "4 cm"), ("Frame depth", "20 cm")]:
        page.get_by_label(label, exact=True).select_option(size)
    page.locator(".modal").get_by_role("button", name="Send Request").click()
    expect(page).to_have_url("/dashboard")
    expect(page.get_by_role("heading", name="برج دبي")).to_be_visible()
    expect(page.get_by_text("Your request has been sent to InWinn.")).to_be_visible()

    [request] = customer.requests()
    expected = {
        **form, "quantity": 8, "door_width": 0.9, "door_height": 2.2, "door_thickness": 0.04, "delivery_method": "delivery",
        "door_design_id": 7, "wood_id": photo["id"], "door_color_url": photo["texture_url"],
        "frame_color_url": plain["texture_url"], "frame_thickness": 0.2, "status": "pending",
    }
    assert {key: request[key] for key in expected} == expected


def test_the_list_of_designs(page, designer):
    designer()
    for number in range(1, 18):
        choose_design(page, number)
        expect(chosen(page, "Design")).to_have_count(1)
        expect(chosen(page, "Design")).to_contain_text(f"D{number} ")


def test_the_chosen_color_is_marked(page, customer, designer):
    designer()
    for color in colors(customer):
        choose(page, color["name"])
        expect(chosen(page, "Door color")).to_have_text(color["name"])
    frame = colors(customer)[1]["name"]
    choose(page, frame, "Frame color")
    expect(chosen(page, "Frame color")).to_have_text(frame)
    expect(chosen(page, "Door color")).to_have_text(colors(customer)[2]["name"])  # the frame has its own color


def test_a_new_request_starts_with_the_standard_size(page, customer, designer):
    designer()
    save(page)
    expect(page).to_have_url("/dashboard")
    [request] = customer.requests()
    assert [request[name] for name in ("door_width", "door_height", "door_thickness", "frame_thickness")] == [0.8, 2.1, 0.045, 0.15]


def test_an_old_size_stays_until_somebody_changes_it(page, customer, designer):
    request = customer.send_request(door_height=2.2)
    saved = []

    def answer(route):  # new requests can't have such a size, so the page only believes that this one has it
        if route.request.method == "PUT":
            saved.append(route.request.post_data_json)
        route.fulfill(json={**request, "door_width": 1.5})
    page.route(f"{API}/api/projects/{request['id']}", answer)
    designer(request)
    save(page, "Save Changes")
    expect(page).to_have_url("/dashboard")
    assert (saved[0]["door_width"], saved[0]["door_height"]) == (1.5, 2.2)


@pytest.mark.parametrize("field, text", [
    ("company_name", ""), ("client_full_name", ""), ("client_phone", ""), ("quantity", "0"), ("quantity", "11"),
])
def test_the_form_refuses(page, customer, designer, field, text):
    designer()
    save(page, **{field: text})
    assert page.locator(f".modal [name={field}]").evaluate("field => field.matches(':invalid')")
    expect(page.locator(".modal")).to_be_visible()
    assert customer.requests() == []


@pytest.mark.parametrize("field", ["company_name", "client_full_name", "client_phone"])
def test_the_form_refuses_only_spaces(page, customer, designer, field):
    designer()
    save(page, **{field: "   "})
    expect(page.locator(f"#request-{field}-hint")).to_have_text("Please fill in this field.")
    assert customer.requests() == []


def test_delivery_needs_an_address(page, customer, designer):
    designer()
    open_form(page)
    expect(page.locator("[name=delivery_address]")).to_have_count(0)
    page.get_by_label("Deliver to an address").check()
    save_button = page.locator(".modal").get_by_role("button", name="Send Request")
    for name in ("company_name", "client_full_name", "client_phone", "delivery_address"):
        page.locator(f".modal [name={name}]").fill("   " if name == "delivery_address" else "Text")
    save_button.click()
    expect(page.get_by_text("Please fill in this field.")).to_be_visible()
    assert customer.requests() == []


def test_an_empty_name_becomes_the_company_name(page, customer, designer):
    designer()
    save(page, name="", company_name="Doors & Co")
    expect(page).to_have_url("/dashboard")
    assert customer.requests()[0]["name"] == "Doors & Co Door Design"


def test_the_name_starts_empty(page, designer):
    designer()
    open_form(page)
    expect(page.locator(".modal [name=name]")).to_have_value("", timeout=3000)


def test_edit_a_request(page, customer, designer):
    photo, plain, _ = colors(customer)
    request = customer.send_request(door_design_id=5, wood_id=plain["id"], door_color_url=plain["texture_url"])
    designer(request)
    expect(page.get_by_role("heading", name="Hotel")).to_be_visible()
    expect(chosen(page, "Design")).to_contain_text("D5 ")
    expect(chosen(page, "Door color")).to_have_text(plain["name"])
    choose_design(page, 6)
    save(page, "Save Changes", name="Hotel 2")
    expect(page).to_have_url("/dashboard")
    expect(page.get_by_text("Your changes are saved.")).to_be_visible()
    [edited] = customer.requests()
    assert (edited["id"], edited["name"], edited["door_design_id"]) == (request["id"], "Hotel 2", 6)
    assert edited["door_color_url"] == plain["texture_url"]


def test_the_form_shows_the_saved_values(page, customer, designer):
    designer(customer.send_request(quantity=8, delivery_method="delivery", delivery_address="1 Test Street"))
    open_form(page)
    for name, text in [("company_name", "Doors & Co"), ("quantity", "8"), ("delivery_address", "1 Test Street")]:
        expect(page.locator(f".modal [name={name}]")).to_have_value(text, timeout=3000)


def test_a_new_request_starts_with_the_profile(page, customer, designer):
    customer.api("PUT", "/auth/me", full_name="Ali", phone_number="+98 912", company_name="Builders", default_delivery_address="2 Street")
    designer()
    open_form(page)
    page.get_by_label("Deliver to an address").check()
    for name, text in [("company_name", "Builders"), ("client_full_name", "Ali"), ("client_phone", "+98 912"), ("delivery_address", "2 Street")]:
        expect(page.locator(f".modal [name={name}]")).to_have_value(text)


def test_a_request_of_somebody_else_does_not_open(page, customer, admin, log_in, problems):
    request = admin.requests()[0] if admin.requests() else admin.send_request(name="Not yours")
    log_in(customer)
    page.goto(f"/designer?project={request['id']}")
    expect(page).to_have_url("/dashboard")
    expect(page.get_by_role("alert")).to_contain_text("The designer could not be opened.")
    problems.clear()


def test_a_failed_save_keeps_the_form_open(page, customer, designer, problems):
    designer()
    for _ in range(10):
        customer.send_request()  # in another window, so this one does not know that the account is full
    save(page)
    expect(page.locator(".modal").get_by_role("button", name="Send Request")).to_be_enabled()
    expect(page.locator(".modal [name=company_name]")).to_have_value("Doors & Co")
    expect(page.get_by_text("Maximum 10 requests allowed per account.")).to_be_visible()
    problems.clear()


def test_back_to_the_dashboard(page, customer, designer):
    designer()
    page.get_by_role("button", name="Back to my requests").click()
    expect(page).to_have_url("/dashboard")
    assert customer.requests() == []


def test_the_back_button_is_not_stretched(page, designer):
    designer()
    assert page.get_by_role("button", name="Back to my requests").bounding_box()["width"] < 300


# The 3D view. The tests compare pictures of it, so they notice whether the door really changes.

def difference(one, two):
    """How many percent of two pictures are clearly different."""
    gray = ImageChops.difference(one, two).convert("L")
    return 100 * sum(gray.histogram()[12:]) / (gray.width * gray.height)


def picture(page):
    """A picture of the 3D view, without the texts on top, taken when nothing moves or loads any more."""
    page.add_style_tag(content=".room-message { visibility: hidden !important }")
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
    choose(page, plain["name"], "Frame color")
    pictures["frame color"] = picture(page)
    choose_design(page, 16)
    pictures["design"] = picture(page)
    expect(page.get_by_text("The 3D room could not be shown")).to_have_count(0)
    names = list(pictures)
    changes = {after: difference(pictures[before], pictures[after]) for before, after in zip(names, names[1:])}
    assert min(changes.values()) > 1, changes


def test_the_photos_of_the_dashboard_also_work_in_the_3d_view(page, customer, log_in):
    """Both use the same files from the memory of the browser. A refused photo is an error in the console."""
    customer.send_request()
    page.unroute_all()  # watching the addresses switches off the memory of the browser
    log_in(customer)
    page.wait_for_load_state("networkidle")
    page.get_by_role("button", name="Edit").click()
    expect(panel(page)).to_be_visible()
    picture(page)


def test_every_design_gives_another_picture(page, designer):
    designer()
    pictures = []
    for number in range(1, 18):
        choose_design(page, number)
        pictures.append(picture(page))
    for one in range(17):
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
    parts = json.loads(WEB_ASSETS.read_text())
    del parts["strength"]  # numbers, not files
    files = names(parts)
    assert len(files) > 20
    for file in files:
        answer = requests.get(f"{API}/design/web/{file}")
        assert answer.status_code == 200, file
        assert "immutable" in answer.headers["Cache-Control"], file  # browsers keep it


def test_every_design_and_color_has_a_picture(page, designer):
    designer()
    for kind in (".design-item", ".color-item"):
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
