from fastapi import APIRouter, HTTPException
from sqlmodel import  select
from app.data.db import SessionDep
from app.models.event import Event
from app.models.user import User
from app.models.registration import Registration

router = APIRouter()

@router.get("/registrations", response_model=list[Registration])
def list_registrations(session: SessionDep):
    """Mostra tutte le registrazioni all'interno del database"""
    return session.exec(select(Registration)).all()


@router.delete("/registrations")
def delete_registrations(username: str, event_id: int, session: SessionDep):
    """Cancella una registrazione dal database identificata da event_id e username dell'utente registrato"""

    event = session.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    """Restituisce errore in caso di evento non esistente"""

    user = session.get(User, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    """Restituisce errore in caso di utente non esistente"""

    registration = session.get(Registration, (username, event.id))
    if registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")
    """Restituisce errore in caso di registrazione non esistente"""
    session.delete(registration)
    session.commit()
    return {"detail": "Registration deleted"}
