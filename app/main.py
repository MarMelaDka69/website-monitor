from fastapi import FastAPI

app = FastAPI(
    title="Website Monitor",
    description="Website availability monitoring service",
    version="0.1.0"
)


@app.get("/")
async def root():
    return {"message": "Website Monitor API"}


@app.get("/health")
async def health():
    return {"status": "ok"}