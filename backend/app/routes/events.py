"""
Events endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Event, Place
from app.schemas import EventResponse, EventCreate, EventUpdate
from app.auth import get_current_user_id
from typing import List, Optional
import uuid

router = APIRouter(
    prefix="/api/events",
    tags=["events"],
)


@router.get("/", response_model=List[EventResponse])
def get_all_events(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    upcoming_only: bool = False
):
    """Get all events"""
    query = db.query(Event)
    
    if upcoming_only:
        query = query.filter(Event.event_date >= datetime.utcnow())
    
    events = query.order_by(Event.event_date).offset(skip).limit(limit).all()
    return events


@router.get("/place/{place_id}", response_model=List[EventResponse])
def get_place_events(
    place_id: int,
    db: Session = Depends(get_db),
    upcoming_only: bool = False
):
    """Get all events for a place"""
    
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    query = db.query(Event).filter(Event.place_id == place_id)
    
    if upcoming_only:
        query = query.filter(Event.event_date >= datetime.utcnow())
    
    events = query.order_by(Event.event_date).all()
    return events


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific event"""
    event = db.query(Event).filter(Event.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event: EventCreate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Create a new event"""
    
    place = db.query(Place).filter(Place.id == event.place_id).first()
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    db_event = Event(
        **event.dict(),
        created_by=current_user
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    
    return db_event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_update: EventUpdate,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Update an event (only by creator)"""
    db_event = db.query(Event).filter(Event.id == event_id).first()
    
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if db_event.created_by != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own events"
        )
    
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_event, field, value)
    
    db.commit()
    db.refresh(db_event)
    
    return db_event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: uuid.UUID = Depends(get_current_user_id)
):
    """Delete an event (only by creator)"""
    db_event = db.query(Event).filter(Event.id == event_id).first()
    
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if db_event.created_by != current_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own events"
        )
    
    db.delete(db_event)
    db.commit()
    
    return None