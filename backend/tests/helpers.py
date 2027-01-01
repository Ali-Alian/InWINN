"""Small things that several test files use."""
from itertools import count

import pytest

PASSWORD = "customer-password"  # of every test account
numbers = count(1)  # makes every email address new

# The smallest complete request
DOOR = {
    "name": "Hotel", "company_name": "Doors & Co", "client_full_name": "Test Customer", "client_phone": "+971501234567",
    "quantity": 2, "door_design_id": 3, "door_color_url": "/design/colors/walnut.jpg", "frame_color_url": "#212121",
}


def known_bug(reason):
    """Marks a test that shows a bug which is not fixed yet.

    The test run stays green while the bug is there. Once the bug is fixed the test
    is reported as FAILED with "XPASS(strict)": then delete this mark from the test.
    """
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"Known bug: {reason}")
