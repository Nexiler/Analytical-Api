from datetime import datetime

from pydantic import BaseModel
from sqlmodel import DateTime, Field
from timescaledb import TimescaleModel
from timescaledb.utils import get_utc_now

# def get_utc_now():
#    return datetime.now(UTC).replace(tzinfo=UTC)


class EventModel(TimescaleModel, table=True):
    # id: int | None = Field(default=None, primary_key=True)
    page: str = Field(index=True)
    description: str | None = ""
    # created_at: datetime = Field(
    #    default_factory=get_utc_not,
    #    sa_type=DateTime(timezone=True),  # type: ignore
    #    nullable=False,
    # )
    updated_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True),  # type: ignore
        nullable=False,
    )

    __chunk_time_interval__ = "INTERVAL 1 day"
    __drop_after__ = "INTERVAL 3 months"


class EventCreateSchema(BaseModel):
    page: str
    description: str | None = ""


class EventUpdateSchema(BaseModel):
    description: str


class EventListSchema(BaseModel):
    results: list[EventModel]
    count: int
