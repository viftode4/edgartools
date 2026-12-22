"""
GitHub Issue: https://github.com/dgunning/edgartools/issues/2200

Ground truth: Adobe 10-K release 0000796343-23-000044 prints
"Shares used to compute basic net income per share" = 459 (shares).
A share count must not be typed as a per-share figure (it became USD/shares).
"""
from edgar.earnings import RowType, _classify_row_type


def test_shares_used_to_compute_per_share_is_a_share_count():
    assert _classify_row_type("Shares used to compute basic net income per share") == RowType.SHARES


def test_weighted_average_shares_stays_shares():
    assert _classify_row_type("Weighted average shares outstanding") == RowType.SHARES


def test_net_income_per_share_based_on_shares_stays_per_share():
    assert _classify_row_type("Net income per share based on weighted average shares outstanding") == RowType.PER_SHARE
