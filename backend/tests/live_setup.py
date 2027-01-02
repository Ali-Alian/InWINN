"""Looks at the live setup (docker-compose.yml and Caddyfile) as a visitor.

./test.sh live-setup runs it with made-up settings. On the live server: docker compose exec backend python -m tests.live_setup
"""
import json
import re
import ssl
import urllib.request
from urllib.error import URLError

from sqlalchemy import create_engine, make_url
from sqlalchemy.exc import OperationalError

from app.config import settings
from app.database import SessionLocal
from app.models import DoorDesign, Wood

WEBSITE = settings.FRONTEND_URL
any_certificate = ssl._create_unverified_context()  # only a real address gets a real certificate


def visit(address, data=None, **headers):
    return urllib.request.urlopen(urllib.request.Request(address, data, headers), context=any_certificate, timeout=10)


# The website opens on every address, and http leads to https
page = visit(WEBSITE)
html = page.read().decode()
assert "<title>InWinn Door Designer</title>" in html
assert visit(f"{WEBSITE}/login").read().decode() == html
assert visit(WEBSITE.replace("https", "http")).url.startswith("https://")
assert page.headers["Strict-Transport-Security"] and page.headers["X-Frame-Options"] == "DENY"

# Everything is compressed, the files stay in the browser, and the website asks the right address for data
script = WEBSITE + re.search(r'src="(/assets/index-.+?\.js)"', html).group(1)
for address in (script, f"{WEBSITE}/api/openapi.json"):
    assert visit(address, **{"Accept-Encoding": "gzip"}).headers["Content-Encoding"] == "gzip"
assert "immutable" in visit(script).headers["Cache-Control"]
assert f"{WEBSITE}/api" in visit(script).read().decode()
assert json.load(visit(f"{WEBSITE}/api/")) == {"message": "Door Designer API is running"}

# Nobody can fill the memory of the server with one huge message
try:
    visit(f"{WEBSITE}/api/api/auth/login", data=bytes(2_000_000))
except URLError as error:  # sometimes the connection is cut before the answer arrives
    assert getattr(error, "code", 413) == 413
else:
    raise AssertionError("The server takes messages of any size")

# The database has the catalog, and does not open with the password from before the launch
with SessionLocal() as db:
    assert db.query(DoorDesign).count() >= 17 and db.query(Wood).count() >= 16
try:
    create_engine(make_url(settings.DATABASE_URL).set(password="postgres")).connect()
except OperationalError:
    pass
else:
    raise AssertionError("The database still accepts the old password")

print("The live setup works.")
