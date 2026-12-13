from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import engine
from app.core.redis import redis_client
from app.sites.router import router as sites_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await redis_client.aclose()
    await engine.dispose()


app = FastAPI(
    title="Website Monitor",
    description="Website availability monitoring service",
    version="0.3.0",
    lifespan=lifespan,
)

app.include_router(sites_router)


@app.get("/")
async def root():
    return {
        "message": "Website Monitor API"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok"
    }