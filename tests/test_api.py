from unittest.mock import Mock

from eolcheck import api

def response(status_code, result=None):
    return Mock(status_code=status_code, json=Mock(return_value={"result": result}))

def test_reties_on_5xx_until_success(monkeypatch):
    expected = {"eolFrom": "2026-10-01"}

    sleeps = []
    monkeypatch.setattr(api.time, "sleep", sleeps.append)

    session = Mock(get=Mock(side_effect=[response(503), response(503), response(200, expected)]))

    assert api.fetch_release(session, "python", "3.10", 5) == expected
    assert session.get.call_count == 3
    assert sleeps == [0.5, 1]

def test_404_means_unknown_after_one_call():
    session = Mock(get=Mock(return_value=response(404)))
    assert api.fetch_release(session, "pyton", "3.12", 5) is None
    assert session.get.call_count == 1