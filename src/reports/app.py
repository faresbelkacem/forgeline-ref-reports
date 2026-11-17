import os

from flask import Flask, Response, jsonify

from .data import iter_reports
from .export import ExportTooLarge, build_csv
from .monitoring import init_monitoring


def create_app() -> Flask:
    init_monitoring()
    app = Flask(__name__)
    default_rows = int(os.environ.get("REPORTS_ROW_COUNT", "1000"))
    label = os.environ.get("SITE_LABEL", "")

    @app.get("/")
    def index():
        banner = f"<p><strong>{label}</strong></p>" if label else ""
        return (
            f"<h1>Reports</h1>{banner}"
            f"<p><a href='/reports'>Reports</a> | <a href='/export.csv'>Export CSV</a></p>"
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok", release=os.environ.get("GIT_SHA", "unknown"))

    @app.get("/reports")
    def reports():
        return jsonify([r for _, r in zip(range(50), iter_reports(default_rows))])

    @app.get("/export.csv")
    def export():
        try:
            body = build_csv(default_rows)
        except ExportTooLarge as e:
            return Response(str(e), status=413, mimetype="text/plain")
        return Response(
            body,
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=reports.csv"},
        )

    @app.get("/boom")
    def boom():
        """Throws on purpose so the error monitor can be checked on the test site."""
        if os.environ.get("ENABLE_BOOM") != "1":
            return Response("not found", status=404)
        raise RuntimeError("boom: deliberate error for monitoring check")

    return app
