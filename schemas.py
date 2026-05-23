# schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EventCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    location: Optional[str] = ""
    date: datetime
    total_tickets: int
    price: Optional[int] = 0


class EventOut(BaseModel):
    id: int
    title: str
    description: str
    location: str
    date: datetime
    available_tickets: int
    price: int
    is_active: bool

    class Config:
        from_attributes = True


class TicketOut(BaseModel):
    id: int
    ticket_code: str
    purchased_at: datetime
    checked_in: bool
    event: EventOut

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    is_admin: bool

    class Config:
        from_attributes = True
