from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class UserSite(Base):
    __tablename__ = "user_sites"

    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
    )

    site_id: Mapped[int] = mapped_column(
        ForeignKey(
            "sites.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )