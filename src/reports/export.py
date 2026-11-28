"""CSV export.

The simple version: every row is loaded into a list, the whole file is built in
memory, then returned in one piece. It works up to the row limit and then gives
up. A later request can replace it with a streamed export.
"""

import csv
import io

import humanize

from .data import FIELDS, iter_reports

MAX_ROWS = 500_000


class ExportTooLarge(Exception):
    pass


def build_csv(count: int) -> str:
    if count > MAX_ROWS:
        raise ExportTooLarge(
            f"Spreadsheet export gives up above {humanize.intcomma(MAX_ROWS)} rows"
        )
    rows = list(iter_reports(count))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()
