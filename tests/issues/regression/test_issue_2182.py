"""
Regression test for issue #2182: EarningsRelease.to_facts_dataframe() ignored the
column-group row in the body of McDonald's "Net Income and Earnings per Share-Diluted
Reconciliation" tables.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2182

Root cause: the group row ("Net Income" / "Earnings per share - diluted") sits in the table
body, so it never reached the column labels. Diluted EPS of 2.80 was scaled like an amount
(2,800,000 USD), and the "Inc/ (Dec)" columns, which hold percentages, became amounts.

Filing: McDonald's Corp 8-K, EX-99.1, accession 0000063908-25-000006 (quarter and year ended
December 31, 2024).
"""
import gzip
from pathlib import Path
from types import SimpleNamespace

import pytest

from edgar.earnings import EarningsRelease

pytestmark = pytest.mark.fast

FIXTURE = (Path(__file__).parents[2] / "fixtures" / "html_gz" / "mcd" / "8k_2025"
           / "exhibit991-12312024.htm.gz")


def _reconciliation_facts():
    """Facts of the quarter table and the full-year table, in document order."""
    html = gzip.decompress(FIXTURE.read_bytes()).decode("utf-8")
    release = EarningsRelease(SimpleNamespace(content=html, document=FIXTURE.name[:-3]), "1231")
    tables = [t for t in release._extract_tables()
              if any(str(label).strip() == "(Gains)/Charges" for label in t.dataframe.index)]
    assert len(tables) == 2, "McDonald's reconciliation tables not found"
    return [t.to_facts_dataframe() for t in tables]


def _series(facts, label, unit):
    rows = facts[(facts["label"] == label) & (facts["unit"] == unit)]
    return list(rows["numeric_value"])


def test_quarter_diluted_eps_is_per_share_not_scaled():
    quarter, _ = _reconciliation_facts()
    # Q4 2024 then Q4 2023, as printed in the release
    assert _series(quarter, "GAAP", "USD/shares") == pytest.approx([2.80, 2.80])
    assert _series(quarter, "(Gains)/Charges", "USD/shares") == pytest.approx([0.03, 0.15])
    assert _series(quarter, "Non-GAAP", "USD/shares") == pytest.approx([2.83, 2.95])
    assert _series(quarter, "GAAP", "USD") == [2_017_000_000, 2_039_000_000]
    assert 2_800_000 not in set(quarter["numeric_value"])


def test_full_year_diluted_eps_is_per_share_not_scaled():
    _, year = _reconciliation_facts()
    assert _series(year, "GAAP", "USD/shares") == pytest.approx([11.39, 11.56])
    assert _series(year, "GAAP", "USD") == [8_223_000_000, 8_469_000_000]


def test_inc_dec_columns_give_no_amount_facts():
    # Each table has 2 periods x (net income, EPS) x 3 rows. The Inc/(Dec) percentages add none.
    for facts in _reconciliation_facts():
        assert len(facts) == 12
        assert set(facts["unit"]) == {"USD", "USD/shares"}
