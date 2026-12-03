# Website Monitor
# Website Monitor

A web service for monitoring website availability.

## Technology stack

- Python 3.12
- FastAPI
- PostgreSQL
- Redis
- Docker Compose
- Pytest
- GitHub Actions

## Getting started

Copy the environment configuration:

```bash
cp .env.example .env
```

Start the application:

```bash
docker compose up --build
```

Application: http://localhost:8000

Swagger: http://localhost:8000/docs

Health endpoint: http://localhost:8000/health

## Running tests

```bash
docker compose run --rm web python -m pytest -v
```

## Architecture

- PostgreSQL stores normalized website URLs.
- The worker performs periodic HTTP checks.
- Redis stores monitoring results with TTL.
- The API reads monitoring results only from Redis.

## Development

All features must be developed in separate branches
and merged into main through pull requests.

All CI checks must pass before merging.

## Current development stage

Initial project setup. Website monitoring and database
operations will be implemented in subsequent pull requests.