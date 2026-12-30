"""Gives the test its own database, so it never touches your local requests."""
import os

from sqlalchemy import create_engine, make_url, text

local = make_url(os.environ["DATABASE_URL"])

with create_engine(local, isolation_level="AUTOCOMMIT").connect() as connection:
    connection.execute(text("DROP DATABASE IF EXISTS door_designer_test WITH (FORCE)"))
    connection.execute(text("CREATE DATABASE door_designer_test"))

os.environ["DATABASE_URL"] = local.set(database="door_designer_test").render_as_string(hide_password=False)
os.environ["SMTP_EMAIL"] = "test@example.com"  # emails are printed, not sent
os.environ["EMAIL_VERIFICATION"] = "true"  # as on the live server
