from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse


router = APIRouter(
    tags=["Web"],
)

TEMPLATES_DIR = Path(__file__).parent / "templates"


@router.get(
    "/",
    include_in_schema=False,
)
async def index():
    return FileResponse(
        TEMPLATES_DIR / "index.html",
        media_type="text/html",
    )