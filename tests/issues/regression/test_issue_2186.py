"""
Regression test for GH #2186: a label cell with rowspan="2" dropped the row under it.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2186
"""
from types import SimpleNamespace

from edgar.earnings import EarningsRelease

HTML = """<html><body><p>CONSOLIDATED STATEMENTS OF INCOME</p><p>(In millions)</p><table>
<tr><td>Quarters Ended December 31,</td><td>2024</td><td>2023</td></tr>
<tr><td>Revenues</td><td>6,388</td><td>6,406</td></tr>
<tr><td rowspan="2">Cost of sales</td><td>3,000</td><td>2,950</td></tr>
<tr><td>2,900</td><td>2,800</td></tr>
<tr><td>Operating income</td><td>2,843</td><td>2,896</td></tr>
</table></body></html>"""


def _release(html=HTML):
    return EarningsRelease(SimpleNamespace(content=html, document="ex99.htm"), "1231")


def test_rowspan_label_carries_to_the_row_under_it():
    """The continuation row keeps its values, under the label of the cell that spans it."""
    df = _release().tables[0].dataframe
    assert list(df.index) == ["Revenues", "Cost of sales", "Cost of sales", "Operating income"]
    assert df.iloc[1].tolist() == [3000.0, 2950.0]
    assert df.iloc[2].tolist() == [2900.0, 2800.0]


def test_row_after_the_span_keeps_its_own_label():
    """The label stops at the rows it covers: 'Operating income' is not read as 'Cost of sales'."""
    df = _release().tables[0].dataframe
    assert df.iloc[3].tolist() == [2843.0, 2896.0]


def test_numbers_with_no_label_above_them_are_still_not_kept():
    """A row of values with no spanning label above it keeps the old behaviour: no label, no row."""
    html = HTML.replace('<tr><td rowspan="2">Cost of sales</td>', '<tr><td>Cost of sales</td>')
    df = _release(html).tables[0].dataframe
    assert list(df.index) == ["Revenues", "Cost of sales", "Operating income"]
