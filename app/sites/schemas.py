from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SiteCreate(BaseModel):
    url: str = Field(
        min_length=1,
        max_length=2048,
    )


class SiteResponse(BaseModel):
    id: int
    url: str
    created_at: datetime

    status: Literal[
        "online",
        "offline",
        "unknown",
    ] = "unknown"

    last_checked: datetime | None = None

    status_code: int | None = None