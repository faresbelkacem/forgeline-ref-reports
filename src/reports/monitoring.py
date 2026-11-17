"""Error monitor (Sentry). The DSN comes from the environment; no DSN, no reporting."""

import os

import sentry_sdk


def init_monitoring() -> bool:
    dsn = os.environ.get("SENTRY_DSN", "").strip()
    if not dsn:
        return False
    sentry_sdk.init(
        dsn=dsn,
        environment=os.environ.get("SENTRY_ENVIRONMENT", "test_site"),
        release=os.environ.get("GIT_SHA") or None,
    )
    return True
