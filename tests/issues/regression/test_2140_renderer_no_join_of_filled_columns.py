"""Two filled columns are not joined by the empty-left rule (edgartools#2140).

``FastTableRenderer._should_merge_columns`` has a rule that merges two adjacent
columns when the left one is empty in at least 70% of rows. A lone ``%`` in the
left column satisfied it, so the rule joined that column to the figure beside
it, and then chained onto the next one. In the FCX 10-K reserves table, the
Grasberg, Grasberg gold and Morenci figures shared one column.

The fix: the empty-left rule does not apply when some row already has content
in both columns, because the two columns then hold separate values. The "$" and
suffix rules are unchanged.
"""
import pytest

from edgar.documents import parse_html

pytestmark = pytest.mark.fast


def _render(html: str) -> str:
    return parse_html(html).text(table_max_col_width=200)


# Column 1 is empty in 9 of 10 rows. Its only content is a "%" in the row where
# column 2 also has a figure. Columns 2 and 3 are populated in every data row.
TWO_FILLED_COLUMNS = """
<html><body><table>
  <tr><td>Metric</td><td>Alpha</td><td>Beta</td></tr>
  <tr><td>Row 1</td><td></td><td>12.6</td><td>27.0</td></tr>
  <tr><td>Row 2</td><td></td><td>13.1</td><td>28.4</td></tr>
  <tr><td>Row 3</td><td></td><td>14.0</td><td>29.9</td></tr>
  <tr><td>Row 4</td><td></td><td>15.2</td><td>31.0</td></tr>
  <tr><td>Row 5</td><td></td><td>16.8</td><td>32.5</td></tr>
  <tr><td>Row 6</td><td></td><td>17.3</td><td>33.1</td></tr>
  <tr><td>Row 7</td><td></td><td>18.9</td><td>34.7</td></tr>
  <tr><td>Row 8</td><td></td><td>19.2</td><td>35.8</td></tr>
  <tr><td>Row 9</td><td></td><td>20.6</td><td>36.4</td></tr>
  <tr><td>Change</td><td>%</td><td>(7)</td><td>(6)</td></tr>
</table></body></html>
"""


def test_filled_columns_are_not_joined():
    """A row with a figure in both columns keeps them apart.

    Before the fix the "%" in the left column was joined to the "(7)" beside it
    and rendered as "% (7)" in one cell.
    """
    text = _render(TWO_FILLED_COLUMNS)
    change_line = next(line for line in text.splitlines() if line.strip().startswith("Change"))
    assert "% (7)" not in change_line
    assert "(7)" in change_line
    assert "(6)" in change_line
