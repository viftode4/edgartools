"""A period date row under an "(Unaudited)" or "As of" title keeps its dates.

GitHub Issue: https://github.com/dgunning/edgartools/issues/2195 (review of PR #2203)

Earnings releases print "(Unaudited)" or "As of" above a row of period dates such as
"March 31, 2026 | December 31, 2025", then the figures. The title spans the value
columns, so it is kept as a header, but the date row under it was lost: the periods
of the figures disappeared from the rendered table. General Dynamics
0000040533-26-000036 and ARCC 0001628280-26-067382 show the pattern. Offline.
"""
import pytest

from edgar.documents import HTMLParser, ParserConfig

pytestmark = pytest.mark.fast

GAP = "<td colspan='3'></td>"


def _parse(rows_html):
    html = "<html><body><table>" + rows_html + "</table></body></html>"
    document = HTMLParser(ParserConfig(enable_parallel=False, max_workers=1)).parse(html.encode())
    return document.tables[0]


def _cell(text, span=3):
    return f"<td colspan='{span}'>{text}</td>"


def _figures():
    return (
        "<tr>" + _cell("Revenue") + _cell("$ 1,200") + GAP + _cell("$ 1,100") + "</tr>"
        + "<tr>" + _cell("Net income") + _cell("300") + GAP + _cell("250") + "</tr>"
    )


def _header_texts(table):
    return [cell.content for row in table.headers for cell in row]


@pytest.mark.parametrize("title", ["(Unaudited)", "As of"])
def test_date_row_under_title_keeps_its_dates(title):
    table = _parse(
        f"<tr><td colspan='3'></td>{GAP}<td colspan='6'>{title}</td></tr>"
        "<tr><td colspan='3'></td>" + _cell("March 31, 2026") + GAP + _cell("December 31, 2025") + "</tr>"
        + _figures()
    )
    assert "March 31, 2026" in _header_texts(table)
    assert "December 31, 2025" in _header_texts(table)
    text = table.text()
    assert text.index("March 31, 2026") < text.index("Revenue")


def test_title_over_date_columns_is_not_lost():
    table = _parse(
        f"<tr>{GAP * 3}<td colspan='6'>(Unaudited)</td></tr>"
        "<tr>" + _cell("") + _cell("March 31, 2026") + GAP + _cell("December 31, 2025") + "</tr>"
        + _figures()
    )
    text = table.text()
    assert "(Unaudited)" in text
    assert "March 31, 2026" in text
    assert "December 31, 2025" in text
