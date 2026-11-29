import csv
import io

import pytest

from reports import export
from reports.app import create_app


def test_export_200000_rows():
    text = export.build_csv(200_000)
    rows = list(csv.reader(io.StringIO(text)))
    assert len(rows) == 200_001
    assert rows[0][0] == "id"
    assert rows[-1][0] == "200000"


def test_export_too_large():
    with pytest.raises(export.ExportTooLarge) as excinfo:
        export.build_csv(export.MAX_ROWS + 1)
    assert str(excinfo.value) == "This report has 500,001 rows; the limit is 500,000 rows."


def test_export_endpoint_too_large(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", str(export.MAX_ROWS + 1))
    r = create_app().test_client().get("/export.csv")
    assert r.status_code == 413
    assert r.text == "This report has 500,001 rows; the limit is 500,000 rows."


def test_export_endpoint(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get("/export.csv")
    assert r.status_code == 200
    assert r.mimetype == "text/csv"
    assert len(r.text.strip().splitlines()) == 11


def test_health_reports_release(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    assert create_app().test_client().get("/health").json["release"] == "abc123"
