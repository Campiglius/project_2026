from fastapi import  APIRouter, HTTPException, Response
from sqlmodel import  select, delete
from datetime import datetime, timezone
from app.data.db import SessionDep
from app.models.event import Event, EventCreate
from app.models.user import User, UserCreate
from app.models.registration import Registration
router = APIRouter()

def normalize_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)
"""Normaliziamo datetime per il fuso orario utc"""



@router.get("/users", response_model=list[User])
def list_users(session: SessionDep):
    return session.exec(select(User)).all()
""""""


@router.get("/users/{username}", response_model=User)
def get_user(username: str, session: SessionDep):
    user = session.get(User, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
""""""


@router.post("/users", response_model=User, status_code=201)
"""richiesta API per aggiungere un utente al database"""
def create_user(user: UserCreate, session: SessionDep):
    if session.get(User, user.username) is None:
        raise HTTPException(status_code=409, detail="User already exists")
    db_user = User(
        name=user.name,
        email=user.email,
        username=user.username,
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@router.delete("/users", status_code=200)
def delete_all_user(session: SessionDep):
    result = session.exec(delete(User))
    session.commit()
    return {"deleted count": result.rowcount}
"""richiesta API per cancellare tutti gli utente, restituisce il numero di utente cancellati"""


@router.delete("/users/{username}", status_code=200)
def delete_user(username: str, session: SessionDep):
    db_user = session.get(User, username)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(db_user)
    session.commit()
    return {"deleted": True, "username": username}
"""richista API per cancellare un singolo utente in base all'id, restituisce l'id dell'utente cancellato"""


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