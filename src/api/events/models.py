from datetime import datetime

from pydantic import BaseModel
from sqlmodel import Field
from timescaledb import TimescaleModel

# def get_utc_now():
#    return datetime.now(UTC).replace(tzinfo=UTC)

"""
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
"""


class EventModel(TimescaleModel, table=True):
    page: str = Field(index=True)
    user_agent: str | None = Field(default="", index=True)
    ip_address: str | None = Field(default="", index=True)
    referrer: str | None = Field(default="", index=True)
    session_id: str | None = Field(index=True)
    duration: int | None = Field(default=0)

    __chunk_time_interval__ = "INTERVAL 1 day"
    __drop_after__ = "INTERVAL 3 months"


class EventCreateSchema(BaseModel):
    page: str
    user_agent: str | None = Field(default="", index=True)
    ip_address: str | None = Field(default="", index=True)
    referrer: str | None = Field(default="", index=True)
    session_id: str | None = Field(index=True)
    duration: int | None = Field(default=0)


"""
class EventUpdateSchema(BaseModel):
    description: str
"""


class EventListSchema(BaseModel):
    results: list[EventModel]
    count: int


class EventBucketSchema(BaseModel):
    bucket: datetime
    page: str
    ua: str | None = ""
    operating_system: str | None = ""
    avg_duration: float | None = 0.0
    count: int
