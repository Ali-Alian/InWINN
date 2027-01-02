"""The settings of the live website."""
import pytest
from pydantic import ValidationError

from app.config import Settings

LIVE = {"DATABASE_URL": "postgresql://postgres:database-password@db/door_designer", "FRONTEND_URL": "https://inwinn.test"}


@pytest.mark.parametrize("key", ["test", "your-super-secret-key-change-this-in-production-please-and-thank-you", "0123456789abcdef" * 3])
def test_the_live_website_refuses_an_unsafe_key(key):
    with pytest.raises(ValidationError, match="openssl rand -hex 32") as error:
        Settings(**LIVE, SECRET_KEY=key)
    assert key not in str(error.value) and "database-password" not in str(error.value)


def test_the_live_website_starts_with_a_random_key():
    assert Settings(**LIVE, SECRET_KEY="0123456789abcdef" * 4)


def test_the_local_start_works_with_any_key():
    assert Settings(**{**LIVE, "FRONTEND_URL": "http://localhost:5173"}, SECRET_KEY="test")
