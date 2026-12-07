from datetime import date

from eolcheck.rules import status

import pytest

TODAY = date(2026, 12, 7)

@pytest.mark.parametrize("eol_from, expected", [
    (date(2026, 10, 1), "eol"),
    (date(2026, 12, 7), "eol"),
    (date(2026, 12, 31), "soon"),
    (date(2027, 4, 30), "ok"),
])
def test_eol_today(eol_from, expected):
    assert status(eol_from, TODAY, 90) == expected