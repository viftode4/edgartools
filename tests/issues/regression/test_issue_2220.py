"""An annual period should not take its value from a later 10-Q (proposed rule, awaiting maintainer decision).

GitHub Issue: https://github.com/dgunning/edgartools/issues/2220

Spirit AeroSystems (CIK 1364885), NetIncomeLoss, 2024-01-01 to 2024-12-31, from SEC
Company Facts:

- 10-K filed 2025-02-28, accession 0001628280-25-009088: -2,139,800,000
- 10-Q filed 2025-10-31, accession 0001364885-25-000011: +2,139,800,000

On main, ``latest_filed_per_period()`` keeps the 10-Q row, so a year with a net loss
reads as a profit. The rule tested here is the one the issue asks about: for an
annual period, the 10-K / 20-F / 40-F fact outranks a later 10-Q fact.
"""
from datetime import date

import pytest

from edgar.entity.models import FinancialFact
from edgar.entity.query import FactQuery

pytestmark = pytest.mark.fast


def _fact(value, filing_date, form_type, accession):
    return FinancialFact(
        concept='us-gaap:NetIncomeLoss', taxonomy='us-gaap', label='Net income (loss)',
        value=value, numeric_value=float(value), unit='USD',
        period_start=date(2024, 1, 1), period_end=date(2024, 12, 31),
        period_type='duration', filing_date=filing_date, form_type=form_type,
        accession=accession,
    )


@pytest.fixture
def spirit_facts():
    return [
        _fact(-2139800000, date(2025, 2, 28), '10-K', '0001628280-25-009088'),
        _fact(2139800000, date(2025, 10, 31), '10-Q', '0001364885-25-000011'),
    ]


def test_annual_period_keeps_the_10k_over_a_later_10q(spirit_facts):
    rows = FactQuery(spirit_facts, indices={}).latest_filed_per_period().execute()
    assert [f.value for f in rows] == [-2139800000]
    assert [f.accession for f in rows] == ['0001628280-25-009088']

