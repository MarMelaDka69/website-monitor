# AGENTS.md

## Project overview

Website availability monitoring service built with
FastAPI, PostgreSQL, Redis and Docker Compose.

## Project structure

- app/sites: website storage and API.
- app/normalization: URL normalization.
- app/monitoring: background checks and Redis storage.
- app/web: HTML interface.
- app/core: configuration and shared connections.
- tests: automated tests.
- migrations: database migrations.

## Architecture rules

- HTTP checks must only be performed by the worker.
- API handlers must never contact monitored websites.
- Monitoring statuses must only be read from Redis.
- Website URLs must be normalized before storage.
- Duplicate normalized URLs must not be stored.
- Internal network addresses must be rejected.
- Configuration must use environment variables.

## Testing

Run tests:

```bash
python -m pytest -v
```

Run tests in Docker:

```bash
docker compose run --rm web python -m pytest -v
```

HTTP requests in worker unit tests must be mocked.

Integration tests must use PostgreSQL and Redis.

## Git workflow

- Never push directly to main.
- Create a separate branch for each feature.
- Keep pull requests small.
- Include test instructions in pull requests.
- All CI checks must pass before merging.

## Restrictions

- Never commit secrets or .env files.
- Never disable tests to make CI pass.
- Do not modify unrelated modules.
- Do not bypass URL validation.
- Do not perform live website checks in API handlers.