"""A share unit in a table further up must not scale a table that states its own dollar unit.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2225

Ground truth: Gaia (formerly Gaiam, CIK 1089872) Exhibit 99.1, accession
0001193125-12-451905, filed 2012-11. A reconciliation caption above the affected table
reads "(unaudited, shares in millions)". The affected table, "2011 results with Real
Goods Solar consolidated", is captioned "(In thousands, except per share data)" and
reports weighted-average shares of 22,704 (basic and diluted, Q3 2012) and 23,205 (Q3
2011). Those counts are in thousands as printed and must not become 22.7 billion.

The table states no share unit of its own, so under the ruling on GitHub #2179 its
share rows stay as printed. The share unit declared further up belongs to the
reconciliation table, not to this one.
"""

from pathlib import Path
from types import SimpleNamespace

from edgar.earnings import EarningsRelease

FIXTURES = Path(__file__).parents[2] / "fixtures" / "html" / "issue2225"
GAIAM = FIXTURES / "gaiam_ex991_0001193125-12-451905.htm"


def _frames(content):
    release = EarningsRelease(SimpleNamespace(content=content, document="gaiam_ex991.htm"))
    return [table.to_facts_dataframe() for table in release._extract_tables()]


def _basic_values(frames):
    return [float(v) for frame in frames for v in frame.loc[frame['label'] == 'Basic', 'numeric_value']]


def test_table_with_own_thousands_caption_keeps_share_counts_as_printed():
    """Gaiam Q3 2012: basic weighted-average shares 22,704 and 23,205 stay in thousands as printed."""
    frames = _frames(GAIAM.read_text(encoding="utf-8", errors="ignore"))
    values = _basic_values(frames)

    assert 22704.0 in values
    assert 23205.0 in values


def test_no_share_count_is_scaled_from_the_table_above():
    """No basic share count in the filing is scaled to billions by the 'shares in millions' caption above."""
    frames = _frames(GAIAM.read_text(encoding="utf-8", errors="ignore"))

    assert not [v for v in _basic_values(frames) if v >= 1_000_000_000]
