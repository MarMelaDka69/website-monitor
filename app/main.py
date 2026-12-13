import logging

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import engine
from app.core.redis import redis_client
from app.core.health import check_dependencies

from app.sites.router import router as sites_router
from app.web.router import router as web_router


logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Website Monitor API started")

    try:
        yield

    finally:
        logger.info("Website Monitor API shutting down")

        await redis_client.aclose()
        await engine.dispose()


app = FastAPI(
    title="Website Monitor",
    description="Website availability monitoring service",
    version="1.0.0",
    lifespan=lifespan,
)


STATIC_DIR = (
    Path(__file__).parent
    / "web"
    / "static"
)


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


app.include_router(sites_router)
app.include_router(web_router)


@app.get("/health")
async def health():
    return {
        "status": "ok"
    }


@app.get("/ready")
async def readiness():
    result = await check_dependencies()

    return JSONResponse(
        content=result,
        status_code=(
            200 if result["status"] == "ok" else 503
        ),
    )