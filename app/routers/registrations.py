from fastapi import APIRouter, HTTPException
from sqlmodel import  select
from app.data.db import SessionDep
from app.models.event import Event
from app.models.user import User
from app.models.registration import Registration

router = APIRouter()

@router.get("/registrations", response_model=list[Registration])
def list_registrations(session: SessionDep):
    return session.exec(select(Registration)).all()
"""richiesta API per mostrare tutte le registrazioni inerenti ad un evento"""


@router.delete("/registrations")
def delete_registrations(username: str, event_id: int, session: SessionDep):
    event = session.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    user = session.get(User, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    registration = session.get(Registration, (username, event.id))
    if registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")

    session.delete(registration)
    session.commit()
    return {"detail": "Registration deleted"}
"""richiesta API per cancellare una singola registrazione in base ad username ed id dell'evento"""