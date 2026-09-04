from fastapi import APIRouter, Depends
from fastapi.exceptions import HTTPException
from sqlmodel import Session, col, select
from timescaledb.utils import get_utc_now

from api.db.session import get_session

from .models import EventCreateSchema, EventListSchema, EventModel, EventUpdateSchema

router = APIRouter()


# List Read
@router.get("/", response_model=EventListSchema)
def read_events(session: Session = Depends(get_session)):
    query = select(EventModel).order_by(col(EventModel.id).desc()).limit(10)
    results = session.exec(query).all()
    return {
        "results": results,
        "count": len(results),
    }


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
    print(payload)
    data = payload.model_dump()
    obj = EventModel.model_validate(data)
    print(obj)
    session.add(obj)
    session.commit()
    session.refresh(obj)
    print(obj)
    return obj


# Update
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


# Delete
@router.delete("/{event_id}")
def delete_event(event_id: int, session: Session = Depends(get_session)):
    query = select(EventModel).where(EventModel.id == event_id)
    obj = session.exec(query).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Event not Found")

    session.delete(obj)
    session.commit()
    return {"ok": True}
