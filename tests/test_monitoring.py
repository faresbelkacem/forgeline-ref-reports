import sentry_sdk

from reports.monitoring import init_monitoring


def test_no_dsn_no_reporting(monkeypatch):
    monkeypatch.delenv("SENTRY_DSN", raising=False)
    assert init_monitoring() is False


def test_environment_and_release(monkeypatch):
    monkeypatch.setenv("SENTRY_DSN", "http://public@127.0.0.1:9/1")
    monkeypatch.setenv("SENTRY_ENVIRONMENT", "test_site")
    monkeypatch.setenv("GIT_SHA", "deadbeef")
    assert init_monitoring() is True
    opts = sentry_sdk.get_client().options
    assert opts["environment"] == "test_site"
    assert opts["release"] == "deadbeef"
    sentry_sdk.get_client().close()
