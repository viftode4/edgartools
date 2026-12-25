"""
search_filings(items=...) returned filings for a different 8-K item.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2207

SEC full-text search sometimes ignores the ``items`` parameter and answers with
another item's filings. Asking for item 5.02 returned filings whose item list
was ``['1.05', '7.01', '9.01']``, and the client filter kept none of them, so
the caller saw a silent wrong answer. A page with a filing that has none of the
requested items is now refused with an error naming the SEC mismatch, on the
first page and on later pages.
"""
from types import SimpleNamespace

import pytest

from edgar.exceptions import TransportError
from edgar.search import efts


def _body(*hits):
    import json
    return json.dumps({
        "took": 5, "timed_out": False,
        "hits": {"total": {"value": len(hits), "relation": "eq"}, "max_score": None,
                 "hits": list(hits)},
    }).encode()


def _hit(accession, items):
    return {
        "_id": f"{accession}:doc.htm",
        "_score": 1.0,
        "_source": {"adsh": accession, "form": "8-K", "file_type": "8-K", "file_date": "2025-03-04",
                    "display_names": ["Example Co"], "ciks": ["0000000001"], "items": items},
    }


WRONG_ITEM_BODY = _body(_hit("0000000001-25-000001", ["1.05", "7.01", "9.01"]))
RIGHT_ITEM_BODY = _body(_hit("0000000001-25-000002", ["5.02", "9.01"]))


@pytest.fixture
def fake_efts(monkeypatch):
    state = {"body": None}

    def fake_get(url, params=None, **kwargs):
        return SimpleNamespace(content=state["body"])

    monkeypatch.setattr("edgar.httprequests.get_with_retry", fake_get)
    return state


def test_wrong_item_page_is_refused_not_filtered_to_empty(fake_efts):
    fake_efts["body"] = WRONG_ITEM_BODY
    with pytest.raises(TransportError, match="different item"):
        efts.search_filings(forms="8-K", items="5.02", start_date="2025-01-01", end_date="2025-12-31")


def test_matching_item_page_is_returned(fake_efts):
    fake_efts["body"] = RIGHT_ITEM_BODY
    result = efts.search_filings(forms="8-K", items="5.02", start_date="2025-01-01", end_date="2025-12-31")
    assert [r.accession_number for r in result.results] == ["0000000001-25-000002"]


def test_no_items_filter_does_not_check(fake_efts):
    fake_efts["body"] = WRONG_ITEM_BODY
    result = efts.search_filings("tariff", forms="8-K", start_date="2025-01-01", end_date="2025-12-31")
    assert len(result.results) == 1
