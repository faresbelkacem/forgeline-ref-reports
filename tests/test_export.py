import csv
import io
import re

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
    with pytest.raises(export.ExportTooLarge):
        export.build_csv(export.MAX_ROWS + 1)


def test_export_endpoint(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get("/export.csv")
    assert r.status_code == 200
    assert r.mimetype == "text/csv"
    assert len(r.text.strip().splitlines()) == 11


def test_health_reports_release(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    assert create_app().test_client().get("/health").json["release"] == "abc123"


def _filename(response) -> str:
    disposition = response.headers["Content-Disposition"]
    return disposition.split("filename=", 1)[1]


def test_home_page_has_name_field_and_download_button(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get("/")
    assert r.status_code == 200
    assert "href='/export.csv'" in r.text
    assert "name='name'" in r.text
    assert "<button" in r.text
    assert "Download" in r.text


def test_export_uses_typed_name(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get("/export.csv", query_string={"name": "Q1 Sales"})
    assert r.status_code == 200
    assert _filename(r) == "q1-sales.csv"


def test_export_name_is_cleaned(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get(
        "/export.csv", query_string={"name": "  Q1 Sales: Café & Co!!  "}
    )
    assert _filename(r) == "q1-sales-cafe-co.csv"


def test_export_name_has_only_safe_characters(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    client = create_app().test_client()
    for typed in ["Q1 Sales", "  Q1 SALES: Café & Co!!  ", "naïve café 2024", "Straße/Test"]:
        name = _filename(client.get("/export.csv", query_string={"name": typed}))
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.csv", name)


def test_export_empty_name_keeps_default(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    client = create_app().test_client()
    assert _filename(client.get("/export.csv")) == "reports.csv"
    assert _filename(client.get("/export.csv", query_string={"name": ""})) == "reports.csv"


def test_export_punctuation_only_name_keeps_default(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    r = create_app().test_client().get("/export.csv", query_string={"name": "!!! --- ???"})
    assert _filename(r) == "reports.csv"


def test_export_name_is_deterministic(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    client = create_app().test_client()
    first = _filename(client.get("/export.csv", query_string={"name": "Q1 Sales"}))
    second = _filename(client.get("/export.csv", query_string={"name": "Q1 Sales"}))
    assert first == second == "q1-sales.csv"


def test_export_with_name_has_same_report(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", "10")
    client = create_app().test_client()
    default = client.get("/export.csv")
    named = client.get("/export.csv", query_string={"name": "Q1 Sales"})
    assert named.text == default.text
    assert list(csv.reader(io.StringIO(named.text))) == list(
        csv.reader(io.StringIO(default.text))
    )


def test_export_too_large_message_unchanged(monkeypatch):
    monkeypatch.setenv("REPORTS_ROW_COUNT", str(export.MAX_ROWS + 1))
    r = create_app().test_client().get("/export.csv", query_string={"name": "Q1 Sales"})
    assert r.status_code == 413
    assert r.text == f"Spreadsheet export gives up above {export.MAX_ROWS} rows"
