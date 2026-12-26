"""Earnings release facts: an empty table cell became a fact with value "nan".

GitHub Issue: https://github.com/dgunning/edgartools/issues/2214

to_facts_dataframe() skipped only None cells. pandas keeps an empty cell as NaN in a column
of floats, so a cell with nothing in it gave a row with value "nan" and numeric_value NaN.
An empty cell now gives no fact.

Ground truth: McDonald's earnings 8-K 0000063908-25-000006 (quarter ended December 31, 2024),
EX-99.1 committed under tests/fixtures/html_gz/mcd/8k_2025.
"""
import gzip
import math
from pathlib import Path
from types import SimpleNamespace

import pytest

from edgar.earnings import EarningsRelease

pytestmark = pytest.mark.fast

FIXTURES = Path(__file__).parents[2] / "fixtures" / "html_gz"

HTML = """<html><body><p>CONSOLIDATED STATEMENTS OF INCOME</p><p>(In millions)</p><table>
<tr><td></td><td>Three Months Ended December 31, 2024</td><td>Three Months Ended December 31, 2023</td></tr>
<tr><td>Revenue</td><td>100</td><td>90</td></tr>
<tr><td>Restructuring charges</td><td>5</td><td></td></tr>
<tr><td>Net income</td><td>20</td><td>18</td></tr>
</table></body></html>"""


def _facts(html):
    return EarningsRelease(SimpleNamespace(content=html, document="ex99.htm"), "1231").to_facts_dataframe()


def test_empty_cell_in_numeric_column_gives_no_fact():
    facts = _facts(HTML)
    assert len(facts) == 5
    restructuring = facts[facts["label"] == "Restructuring charges"]
    assert list(restructuring["numeric_value"]) == [5_000_000.0]
    assert [str(d) for d in restructuring["period_end"]] == ["2024-12-31"]
    assert not facts["numeric_value"].isna().any()
    assert "nan" not in set(facts["value"])


def test_other_cells_unchanged():
    facts = _facts(HTML)
    got = {(r.label, str(r.period_end)): r.numeric_value for r in facts.itertuples()}
    assert got == {
        ("Revenue", "2024-12-31"): 100e6, ("Revenue", "2023-12-31"): 90e6,
        ("Restructuring charges", "2024-12-31"): 5e6,
        ("Net income", "2024-12-31"): 20e6, ("Net income", "2023-12-31"): 18e6,
    }


def test_text_in_column_still_gives_no_fact():
    facts = _facts(HTML.replace("<td>18</td>", "<td>n/a</td>"))
    assert len(facts) == 4


def test_mcdonalds_has_no_empty_facts():
    path = next((FIXTURES / "mcd" / "8k_2025").glob("*.htm.gz"))
    html = gzip.decompress(path.read_bytes()).decode("utf-8")
    facts = EarningsRelease(SimpleNamespace(content=html, document=path.name[:-3]), "1231").to_facts_dataframe()
    assert not facts["numeric_value"].map(math.isnan).any()
    assert "nan" not in set(facts["value"])
    row = facts[(facts["label"] == "Revenues from franchised restaurants")
                & (facts["period_end"].astype(str) == "2024-12-31")
                & (facts["period_start"].astype(str) == "2024-10-01")]
    assert list(row["numeric_value"]) == [3_958_000_000.0]
