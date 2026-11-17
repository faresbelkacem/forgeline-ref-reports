# reports (Forgeline reference repository, Python)

A small reports tool with a CSV export. Seed of `forgeline-ref-reports` (story E0.S11).
The simple export in `src/reports/export.py` builds the whole file in memory and gives up above 500,000 rows. It handles 200,000 rows and is the place a later request can improve.

## Stored commands (argument lists)

| Name | Command |
| --- | --- |
| setup | `["uv","sync"]` |
| test | `["uv","run","pytest"]` |
| lint | `["uv","run","ruff","check"]` |
| start | `["uv","run","python","-m","reports"]` (127.0.0.1:8000) |

Python is pinned to 3.13 (`.python-version`, `requires-python`; one of the versions section 19.4 leaves to pin). Dependencies: `uv`, lockfile `uv.lock`.

## Error monitor

Sentry SDK, DSN from `SENTRY_DSN` (never committed). `environment` is `SENTRY_ENVIRONMENT` (`test_site` or `production`), `release` is the commit SHA from `GIT_SHA`. `/boom` throws on purpose on the test site (`ENABLE_BOOM=1`).

## Deployment

`deploy/compose.test-site.yml` (project and resources `forgeline-e0s11-test-site`, 127.0.0.1:18081) and `deploy/compose.production.yml` (`forgeline-e0s11-production`, 127.0.0.1:18082, labelled demonstration production). Run with `GIT_SHA=<sha> docker compose -f deploy/... up -d --build`.

## Section 11.8 checklist

| Need | State |
| --- | --- |
| Stored commands | Done. Checked on the host; `./scripts-check.sh` runs them in a clean container. |
| Pipeline for `forgeline/*` branches | Workflow written (`ci.yml`, read-only token, no secrets). Environment secrets, branch policy and safety check: pending E0.S8/E0.S12. |
| Test-site deploy | Workflow and Compose written (`deploy-test-site.yml`, environment `test_site`). Running on the guest and the recorded deployment: pending E0.S8/E0.S12. |
| Production deploy | Workflow and Compose written (`deploy-production.yml`, tags `forgeline-release-*`, environment `production`). Protected environment and tag run: pending E0.S8/E0.S12. |
| Error monitor | Code done and unit-tested (environment and release). Real DSN and an event seen in Sentry: pending E0.S8/E0.S12. |
| Branch protection | Pending E0.S8/E0.S12 (needs GitHub). |

## Story acceptance criteria

- AC1 stored commands: done on the host. Clean container run: `./scripts-check.sh`.
- AC2 200,000 row export test: done (`tests/test_export.py`, about 5 s).
- AC3 CI for `forgeline/*` PRs, merge and tag `forgeline-release-1`, deployments recorded for exact commits: pending E0.S8/E0.S12.
- AC4 error on the test site carries `environment=test_site` and the SHA as `release`: unit-tested; live check pending E0.S8/E0.S12.

Runner label: `forgeline-guest` (self-hosted runner on the guest machine).
