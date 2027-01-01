"""The tables, the start data and the script that makes an admin."""
import runpy

from alembic import command
from alembic.config import Config

from app.models import DoorDesign, User, Wood
from app.security import verify_password

ALEMBIC = Config("alembic.ini")


def test_the_migrations_match_the_models():
    """Fails when models.py was changed without a new migration. See README.md."""
    command.check(ALEMBIC)


def test_a_database_from_before_alembic_keeps_its_data(customer):
    customer.send_request(name="Old request")
    command.downgrade(ALEMBIC, "0004")  # without the column of a newer version
    command.stamp(ALEMBIC, "base")  # such a database has the tables, but Alembic knows nothing about them
    command.upgrade(ALEMBIC, "head")
    assert [request["name"] for request in customer.get("/api/projects/").json()] == ["Old request"]


def test_original_material_is_hidden_but_not_deleted(customer, db):
    color = Wood(name="Original Material", texture_url="original")
    db.add(color)
    db.commit()
    request = customer.send_request(wood_id=color.id, door_color_url="original")
    command.downgrade(ALEMBIC, "0004")  # without the column of a newer version
    command.stamp(ALEMBIC, "0001")
    command.upgrade(ALEMBIC, "head")
    assert "original" not in [wood["texture_url"] for wood in customer.get("/api/woods/").json()]
    assert customer.get(f"/api/projects/{request['id']}").json() == request


def test_clear_names_replace_only_the_old_ones(db):
    color = Wood(name="Walnut", texture_url="/design/colors/Wood2.jpg")
    db.add(color)
    db.commit()
    command.downgrade(ALEMBIC, "0002")
    db.expire_all()
    assert [db.get(DoorDesign, 7).name, color.name] == ["Design 7", "Light Oak"]
    db.get(DoorDesign, 8).name = "Our own name"  # given by InWinn
    db.commit()
    command.upgrade(ALEMBIC, "head")
    assert [db.get(DoorDesign, number).name for number in (7, 8)] == ["D7 Capsule", "Our own name"]
    assert color.name == "Walnut"
    db.get(DoorDesign, 8).name = "D8 Ribbon"
    db.delete(color)
    db.commit()


def test_old_wood_photos_are_hidden_but_requests_keep_them(customer, db):
    """The database of a website that already runs: old colors, 16 designs and a request."""
    def offered():
        return {wood["texture_url"]: wood["name"] for wood in customer.get("/api/woods/").json()}

    fresh = offered()
    old = Wood(name="Oak", texture_url="/design/colors/Wood3.jpg")
    db.add(old)
    db.commit()
    request = customer.send_request(wood_id=old.id, door_color_url=old.texture_url)
    command.downgrade(ALEMBIC, "0003")
    # Requests of other tests use these colors, so they only get another address for a while
    photos = {color.id: color.texture_url for color in db.query(Wood) if color.texture_url in fresh and color.texture_url.startswith("/")}
    for number in photos:
        db.get(Wood, number).texture_url = f"away-{number}"
        db.get(Wood, number).is_active = False
    db.delete(db.get(DoorDesign, 17))
    db.commit()
    command.upgrade(ALEMBIC, "head")
    assert offered() == fresh
    assert db.get(DoorDesign, 17).name == "D17 Inlay"
    assert customer.get(f"/api/projects/{request['id']}").json() == request

    db.query(Wood).filter(Wood.texture_url.in_(photos.values())).delete()
    for number, photo in photos.items():
        db.get(Wood, number).texture_url = photo
        db.get(Wood, number).is_active = True
    db.commit()


def test_old_requests_stay_visible_with_the_new_column(customer):
    request = customer.send_request()
    command.downgrade(ALEMBIC, "0004")
    command.upgrade(ALEMBIC, "head")
    assert customer.get("/api/projects/").json() == [request]


def test_filling_the_catalog_again_changes_nothing(customer, db, capsys):
    request = customer.send_request()
    before = [(table, db.query(table).count()) for table in (Wood, DoorDesign)]
    runpy.run_path("scripts/populate_design_data.py")
    assert capsys.readouterr().out.count("nothing changed") == 3
    assert [(table, db.query(table).count()) for table in (Wood, DoorDesign)] == before
    assert customer.get(f"/api/projects/{request['id']}").json() == request


def make_admin(monkeypatch, email):
    answers = iter([email, "New Admin", "admin-password"])
    monkeypatch.setattr("builtins.input", lambda question: next(answers))
    runpy.run_path("scripts/create_admin.py", run_name="__main__")


def test_make_an_admin_account(client, db, monkeypatch):
    make_admin(monkeypatch, "boss@example.com")
    user = db.query(User).filter_by(email="boss@example.com").one()
    assert user.is_admin and verify_password("admin-password", user.hashed_password)
    login = client.post("/api/auth/login", data={"username": "boss@example.com", "password": "admin-password"})
    assert login.status_code == 200


def test_making_an_admin_does_not_change_an_existing_account(customer, monkeypatch, capsys):
    make_admin(monkeypatch, customer.email)
    assert "already exists" in capsys.readouterr().out
    assert customer.get("/api/auth/me").json()["is_admin"] is False
