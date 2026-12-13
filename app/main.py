from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.database import engine
from app.core.redis import redis_client

from app.sites.router import router as sites_router
from app.web.router import router as web_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await redis_client.aclose()
    await engine.dispose()


app = FastAPI(
    title="Website Monitor",
    description="Website availability monitoring service",
    version="0.5.0",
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