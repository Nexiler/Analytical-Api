from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.exceptions import HTTPException
from sqlalchemy import case, func
from sqlmodel import Session, select
from timescaledb.hyperfunctions import time_bucket

from api.db.session import get_session

from .models import EventBucketSchema, EventCreateSchema, EventModel

router = APIRouter()


# List Read
"""
@router.get("/", response_model=EventListSchema)
def read_events(session: Session = Depends(get_session)):
    query = select(EventModel).order_by(col(EventModel.id).desc()).limit(10)
    results = session.exec(query).all()
    return {
        "results": results,
        "count": len(results),
    }
"""

DEFAULT_QUERY_PAGES: list[str] = [
    "/",
    "/about",
    "/pricing",
    "/contact",
    "/blog",
    "/products",
    "/login",
    "/signup",
    "/dashboard",
    "/settings",
]


@router.get("/", response_model=list[EventBucketSchema])
def read_events(
    duration: Annotated[str, Query()] = "1 day",
    pages: Annotated[list | None, Query()] = None,
    session: Session = Depends(get_session),
):
    bucket = time_bucket(duration, EventModel.time)
    lookup_pages = (
        pages if isinstance(pages, list) and len(pages) > 0 else DEFAULT_QUERY_PAGES
    )

    os_case = case(
        (EventModel.user_agent.ilike("%windows%"), "Windows"),
        (EventModel.user_agent.ilike("%macintosh%"), "MacOS"),
        (EventModel.user_agent.ilike("%iphone%"), "IOS"),
        (EventModel.user_agent.ilike("%android%"), "Android"),
        (EventModel.user_agent.ilike("%linux%"), "Linux"),
        else_="Other",
    ).label("operating_system")

    query = (
        select(
            bucket.label("bucket"),
            os_case,
            EventModel.page.label("page"),
            func.avg(EventModel.duration).label("avg_duration"),
            func.count().label("count"),
        )
        .where(
            EventModel.page.in_(lookup_pages),
        )
        .group_by(bucket, os_case, EventModel.page)
        .order_by(bucket, os_case, EventModel.page)
    )

    results = session.exec(query).fetchall()
    return results


# Single Read
@router.get("/{event_id}", response_model=EventModel)
def get_event(event_id: int, session: Session = Depends(get_session)):
    query = select(EventModel).where(EventModel.id == event_id)
    result = session.exec(query).first()
    if not result:
        raise HTTPException(status_code=404, detail="Event not Found")
    return result


# Create
@router.post("/", response_model=EventModel)
def create_event(payload: EventCreateSchema, session: Session = Depends(get_session)):
    data = payload.model_dump()
    obj = EventModel.model_validate(data)
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj


# Update
"""
@router.put("/{event_id}", response_model=EventModel)
def update_event(
    event_id: int, payload: EventUpdateSchema, session: Session = Depends(get_session)
):
    query = select(EventModel).where(EventModel.id == event_id)
    obj = session.exec(query).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Event not Found")

    data = payload.model_dump()
    for k, v in data.items():
        setattr(obj, k, v)
    obj.updated_at = get_utc_now()
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj
"""


# Delete
"""
@router.delete("/{event_id}")
def delete_event(event_id: int, session: Session = Depends(get_session)):
    query = select(EventModel).where(EventModel.id == event_id)
    obj = session.exec(query).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Event not Found")

    session.delete(obj)
    session.commit()
    return {"ok": True}
"""
