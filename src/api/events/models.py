from datetime import UTC, datetime

from pydantic import BaseModel
from sqlmodel import DateTime, Field, SQLModel


def get_utc_not():
    return datetime.now(UTC).replace(tzinfo=UTC)


class EventModel(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    page: str | None = ""
    description: str | None = ""
    created_at: datetime = Field(
        default_factory=get_utc_not,
        sa_type=DateTime(timezone=True),  # type: ignore
        nullable=False,
    )
    updated_at: datetime = Field(
        default_factory=get_utc_not,
        sa_type=DateTime(timezone=True),  # type: ignore
        nullable=False,
    )


class EventCreateSchema(BaseModel):
    page: str
    description: str | None = ""


class EventUpdateSchema(BaseModel):
    description: str


class EventListSchema(BaseModel):
    results: list[EventModel]
    count: int
