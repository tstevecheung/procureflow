from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    BigInteger,
    DateTime,
    Identity,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ProcurementProject(Base):
    __tablename__ = "procurement_projects"
    __table_args__ = (
    CheckConstraint(
        "status IN ('draft', 'sourcing', 'completed', 'cancelled')",
        name="ck_procurement_projects_status",
    ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    project_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    project_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="draft",
    )

    created_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False,
    server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
    DateTime(timezone=True),
    nullable=False,
    server_default=func.now(),
    onupdate=func.now(),
    )
