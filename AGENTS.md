# AGENTS.md

## Project Overview

Website Monitor is a website availability monitoring service built with Python, FastAPI, PostgreSQL, Redis and Docker Compose.

The application must preserve the separation between user-facing API requests and background monitoring.

## Module Responsibilities

- `app/core` — application configuration, database connections, Redis connections and health checks.
- `app/sites` — website models, subscriptions, repository operations, business logic and API routes.
- `app/normalization` — URL normalization and validation.
- `app/monitoring` — asynchronous HTTP checks, DNS security, Redis status storage and background worker.
- `app/web` — HTML, CSS, JavaScript and dashboard routes.
- `migrations` — Alembic database migrations.
- `tests` — unit and integration tests.

## Architecture Rules

1. Only the background worker may perform website availability checks.
2. API handlers must never contact monitored websites.
3. Monitoring statuses must be read exclusively from Redis.
4. Website addresses must be normalized before storage.
5. Canonical website URLs must remain unique in PostgreSQL.
6. Each subscribed website must be checked once per monitoring cycle by the configured single worker.
7. Removing a subscription must not remove another user's subscription.
8. Websites without subscriptions must not be selected for new monitoring cycles.
9. Expired Redis statuses must be represented as unknown.
10. Configuration must be provided through environment variables.

## Security Rules

- Never commit secrets or real `.env` files.
- Keep `.env.example` free of production credentials.
- Do not disable URL validation.
- Do not bypass DNS and public IP address checks.
- Do not enable automatic HTTP redirects without validating every destination.
- Do not disable HTTP timeouts.
- Do not remove concurrency limits.
- Do not render untrusted website URLs using innerHTML.
- Avoid logging credentials, secrets and sensitive URL query parameters.
- Do not describe UUID-based identification as secure authentication.

## Coding Conventions

- Use clear function and variable names.
- Follow PEP 8 conventions.
- Prefer type annotations.
- Keep functions focused on one responsibility.
- Avoid circular imports.
- Preserve asynchronous database and network operations.
- Do not introduce unnecessary frameworks or dependencies.

## Testing

Run unit tests:

```bash
docker compose run --rm web python -m pytest -v
```

Run integration tests after preparing the test database:

```bash
docker compose run --rm -e POSTGRES_DB=website_monitor_test -e REDIS_DB=1 -e RUN_INTEGRATION_TESTS=1 web python -m pytest -v
```

HTTP requests in worker unit tests must be mocked.

Integration tests must use dedicated PostgreSQL and Redis test databases.

Never run destructive tests against production or development data.

New functionality must include relevant automated tests.

## Database Changes

All database schema changes must use Alembic migrations.

Do not manually modify database schemas as a substitute for migrations.

Do not remove existing migrations without an explicit migration strategy.

## Dependency Management

Declare direct dependencies in requirements.txt.

Keep requirements.lock.txt synchronized with the tested Docker environment.

Rebuild and test Docker images after dependency updates.

## Git Workflow

- Never push directly to main.
- Create a dedicated branch for each feature or fix.
- Keep Pull Requests focused and reasonably small.
- Include a description and verification steps in each PR.
- Required GitHub Actions checks must pass before merging.
- Never disable tests or branch protection to bypass failures.

## Restrictions

Do not change unrelated modules without a clear reason.

Do not introduce Celery or SPA frameworks unless explicitly requested.

Do not add external website requests to API handlers.

Do not delete Docker volumes without explicit permission.

Preserve compatibility with the existing API and dashboard unless a breaking change has been approved.