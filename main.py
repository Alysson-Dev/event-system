# main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
import uuid

from database import get_db, init_db, Event, Ticket, User
from auth import get_current_user, require_admin

app = FastAPI(title="Sistema de Eventos e Ingressos")


@app.on_event("startup")
def startup():
    init_db()


# ─── SCHEMAS ──────────────────────────────────────────────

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


# ─── ROTAS PÚBLICAS ───────────────────────────────────────

@app.get("/")
def root():
    return {"msg": "API de Eventos rodando ✅"}


@app.get("/events", response_model=List[EventOut])
def list_events(db: Session = Depends(get_db)):
    """Lista todos os eventos ativos (público)."""
    return db.query(Event).filter(Event.is_active == True).all()


@app.get("/events/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return event


# ─── ROTAS DO USUÁRIO (requer login) ──────────────────────

@app.post("/tickets/buy")
def buy_ticket(
    event_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Compra um ingresso para o evento."""
    event = db.query(Event).filter(Event.id == event_id, Event.is_active == True).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    if event.available_tickets <= 0:
        raise HTTPException(status_code=400, detail="Ingressos esgotados")

    # Verifica se já comprou
    existing = db.query(Ticket).filter(
        Ticket.user_id == user.id,
        Ticket.event_id == event_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Você já possui ingresso para este evento")

    # Cria ingresso
    ticket = Ticket(
        ticket_code=str(uuid.uuid4()),
        user_id=user.id,
        event_id=event_id
    )
    event.available_tickets -= 1

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return {
        "msg": "Ingresso comprado com sucesso!",
        "ticket_code": ticket.ticket_code,
        "event": event.title,
        "date": event.date
    }


@app.get("/my-tickets", response_model=List[TicketOut])
def my_tickets(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Lista os ingressos do usuário logado."""
    return db.query(Ticket).filter(Ticket.user_id == user.id).all()


@app.get("/me")
def me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "is_admin": user.is_admin
    }


# ─── ROTAS ADMIN ──────────────────────────────────────────

@app.post("/admin/events", response_model=EventOut)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Cria um novo evento (somente admin)."""
    event = Event(
        title=data.title,
        description=data.description,
        location=data.location,
        date=data.date,
        total_tickets=data.total_tickets,
        available_tickets=data.total_tickets,
        price=data.price
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@app.put("/admin/events/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Atualiza um evento (somente admin)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")

    event.title = data.title
    event.description = data.description
    event.location = data.location
    event.date = data.date
    event.total_tickets = data.total_tickets
    event.price = data.price
    db.commit()
    db.refresh(event)
    return event


@app.delete("/admin/events/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Desativa um evento (somente admin)."""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    event.is_active = False
    db.commit()
    return {"msg": "Evento desativado com sucesso"}


@app.get("/admin/tickets")
def all_tickets(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Lista todos os ingressos vendidos (somente admin)."""
    tickets = db.query(Ticket).all()
    return [
        {
            "ticket_code": t.ticket_code,
            "user": t.owner.email,
            "event": t.event.title,
            "purchased_at": t.purchased_at,
            "checked_in": t.checked_in
        }
        for t in tickets
    ]


@app.post("/admin/checkin/{ticket_code}")
def checkin(
    ticket_code: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """Faz check-in de um ingresso (somente admin)."""
    ticket = db.query(Ticket).filter(Ticket.ticket_code == ticket_code).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ingresso não encontrado")
    if ticket.checked_in:
        raise HTTPException(status_code=400, detail="Ingresso já utilizado")
    ticket.checked_in = True
    db.commit()
    return {"msg": "Check-in realizado com sucesso ✅"}
