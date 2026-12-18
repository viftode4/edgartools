"""
Regression test for test_is_start_of_quarter failing with pydantic schema errors.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2160

is_start_of_quarter lives in edgar.dates. When a test first imports edgar.funds
inside freeze_time, its pydantic models are class-built under FakeDatetime and
the build fails. tests/conftest.py imports edgar.funds up front so the order is
fixed before any test runs.
"""

from freezegun import freeze_time

from edgar.dates import is_start_of_quarter


def test_is_start_of_quarter_inside_freeze_time():
    with freeze_time("2024-01-01"):
        assert is_start_of_quarter(), "2024-01-01 starts a quarter"
