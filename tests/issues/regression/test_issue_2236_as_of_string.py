"""
Regression test for issue #2236: EntityFacts query as_of() raised TypeError for a
string date ("2019-05-07") while datetime.date worked. The string is now parsed to a date.
Made by SLIME
"""
from datetime import date, datetime

import pytest

from edgar.entity.query import FactQuery


class _Fact:
    def __init__(self, filing_date):
        self.filing_date = filing_date


def _keep(query, facts):
    return [f for f in facts if all(flt(f) for flt in query._filters)]


@pytest.mark.fast
def test_as_of_accepts_iso_string_like_date():
    facts = [_Fact(date(2019, 5, 1)), _Fact(date(2019, 6, 1))]
    q_str = FactQuery(facts, {}).as_of("2019-05-07")
    q_date = FactQuery(facts, {}).as_of(date(2019, 5, 7))
    assert _keep(q_str, facts) == _keep(q_date, facts)
    assert len(_keep(q_str, facts)) == 1


@pytest.mark.fast
def test_as_of_accepts_datetime():
    facts = [_Fact(date(2019, 5, 1)), _Fact(date(2019, 6, 1))]
    q = FactQuery(facts, {}).as_of(datetime(2019, 5, 7, 12, 0))
    assert len(_keep(q, facts)) == 1


@pytest.mark.fast
def test_as_of_rejects_bad_string_before_query_runs():
    with pytest.raises(ValueError):
        FactQuery([], {}).as_of("May 7 2019")
