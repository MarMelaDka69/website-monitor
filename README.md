# Website Monitor

A lightweight web service for monitoring website availability, built with FastAPI, PostgreSQL, Redis and Docker.

## Features

- Periodic asynchronous website availability checks.
- URL normalization and validation.
- Duplicate website prevention.
- Individual website lists using browser-generated UUIDs.
- Website registration and removal.
- Real-time status dashboard.
- Search and status filtering.
- HTTP response code display.
- Automatic dashboard refresh.
- Redis status caching with TTL.
- Basic SSRF protection.
- Automated tests and GitHub Actions CI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API |
| PostgreSQL | Persistent website storage |
| SQLAlchemy | Database access |
| Alembic | Database migrations |
| Redis | Temporary monitoring statuses |
| aiohttp | Asynchronous HTTP requests |
| asyncio | Concurrent background processing |
| HTML, CSS, JavaScript | Web interface |
| Pytest | Automated testing |
| Docker Compose | Container orchestration |
| GitHub Actions | Continuous integration |

## Architecture

The application consists of four Docker services:

- `web` — FastAPI application and web interface.
- `worker` — background website availability checker.
- `postgres` — persistent storage for websites and subscriptions.
- `redis` — temporary monitoring results.

The worker retrieves unique subscribed websites from PostgreSQL, performs asynchronous HTTP requests and stores results in Redis with a configurable TTL.

The API retrieves monitoring statuses exclusively from Redis. User requests never trigger external website availability checks.

## Getting Started

Requirements:

- Git
- Docker
- Docker Compose

Clone the repository:

```bash
git clone https://github.com/MarMelaDka69/website-monitor.git
cd website-monitor
```

Create the environment configuration.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux:

```bash
cp .env.example .env
```

Start the application:

```bash
docker compose up --build -d
```

Database migrations are applied automatically during application startup.

Open:

- Dashboard: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs
- Liveness endpoint: http://localhost:8000/health
- Readiness endpoint: http://localhost:8000/ready

If port 8000 is occupied, change `APP_PORT` in `.env`, for example to 8001.

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| POSTGRES_HOST | postgres | Database hostname |
| POSTGRES_PORT | 5432 | Database port |
| POSTGRES_DB | website_monitor | Database name |
| POSTGRES_USER | monitor | Database user |
| POSTGRES_PASSWORD | change_me | Development database password |
| REDIS_HOST | redis | Redis hostname |
| REDIS_PORT | 6379 | Redis port |
| REDIS_DB | 0 | Redis database index |
| CHECK_INTERVAL | 60 | Monitoring interval in seconds |
| REQUEST_TIMEOUT | 10 | HTTP request timeout in seconds |
| STATUS_TTL | 180 | Monitoring result lifetime in seconds |
| MAX_CONCURRENT_CHECKS | 10 | Maximum concurrent website checks |
| USER_AGENT | WebsiteMonitor/1.0 | Monitoring HTTP User-Agent |
| APP_PORT | 8000 | Published application port |
| LOG_LEVEL | INFO | Application logging level |

The default database password is intended for local development only.

Real secrets must never be committed to the repository.

## Monitoring Statuses

- `online` — HTTP status code between 200 and 399.
- `offline` — unsuccessful HTTP response or connection failure.
- `unknown` — the website has not been checked or its cached result has expired.

HTTP redirects are not followed automatically.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Web dashboard |
| GET | /api/sites | Get the user's website list |
| POST | /api/sites | Register a website |
| DELETE | /api/sites/{site_id} | Remove a website subscription |
| GET | /health | Application liveness |
| GET | /ready | Application readiness |
| GET | /docs | Swagger documentation |

Website API endpoints require the `X-User-ID` UUID header.

The browser automatically generates and stores this identifier in localStorage.

## URL Normalization

Website addresses are normalized before being stored.

The following inputs refer to the same canonical address:

- `Example.com`
- `https://example.com/`
- `example.com:443`

Canonical result:

`https://example.com`

The normalization module validates schemes, hostnames, ports and rejects obvious local and private network addresses.

## Security

The worker implements:

- Public IP address validation.
- Safe DNS resolution.
- Disabled automatic redirects.
- Disabled environment-based HTTP proxies.
- Request timeouts.
- Concurrent request limits.

Website URLs are rendered using safe DOM operations.

The current implementation is intended for educational and local use. UUID-based user identification is not secure authentication. Public production deployment requires additional authentication, rate limiting and network-level egress restrictions.

## Running Tests

Build the test image:

```bash
docker compose build web
```

Run unit tests:

```bash
docker compose run --rm web python -m pytest -v
```

Integration tests require a separate PostgreSQL database and Redis database index.

Create the test database once:

```bash
docker compose exec postgres createdb -U monitor website_monitor_test
```

Apply migrations:

```bash
docker compose run --rm -e POSTGRES_DB=website_monitor_test web alembic upgrade head
```

Run all tests:

```bash
docker compose run --rm -e POSTGRES_DB=website_monitor_test -e REDIS_DB=1 -e RUN_INTEGRATION_TESTS=1 web python -m pytest -v
```

## Project Structure

```text
app/
    core/
    sites/
    normalization/
    monitoring/
    web/
tests/
migrations/
.github/workflows/
Dockerfile
docker-compose.yml
requirements.txt
requirements.lock.txt
.env.example
README.md
AGENTS.md
```

## Development Workflow

All features are developed in separate Git branches and merged into main through Pull Requests.

The main branch must be protected by required CI checks.

GitHub Actions runs automated tests and validates Docker builds.

## Logs

```bash
docker compose logs -f web
docker compose logs -f worker
```

## Stopping the Application

```bash
docker compose down
```

PostgreSQL data is preserved in a Docker volume.

Do not use `docker compose down -v` unless you intentionally want to delete stored database data.

## Version

1.0.0