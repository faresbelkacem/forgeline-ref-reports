"""Deterministic report rows. A stand-in for a database."""

import random
from collections.abc import Iterator
from datetime import date, timedelta

FIELDS = ["id", "title", "owner", "status", "amount_cents", "created_on"]
STATUSES = ["draft", "sent", "paid", "overdue"]
OWNERS = ["ada", "grace", "linus", "margaret", "dennis", "barbara"]


def iter_reports(count: int) -> Iterator[dict]:
    rng = random.Random(42)
    start = date(2025, 1, 1)
    for i in range(1, count + 1):
        yield {
            "id": i,
            "title": f"Report {i}",
            "owner": rng.choice(OWNERS),
            "status": rng.choice(STATUSES),
            "amount_cents": rng.randint(0, 5_000_000),
            "created_on": (start + timedelta(days=rng.randint(0, 600))).isoformat(),
        }
