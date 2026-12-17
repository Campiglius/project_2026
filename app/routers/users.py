from fastapi import  APIRouter, HTTPException, Response
from sqlmodel import  select, delete
from datetime import datetime, timezone
from app.data.db import SessionDep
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
"""Stampa una lista di tutti gli utenti all'interno del database con le loro informazioni"""


@router.get("/users/{username}", response_model=User)
def get_user(username: str, session: SessionDep):
    user = session.get(User, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
"""Stampa le informazioni di un singolo utente nel database in base al suo username"""


@router.post("/users", response_model=User, status_code=201)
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
"""Aggiunge un utente e le sue informazioni al database, restituendo un errore in caso l'username inserito sia già presente"""


@router.delete("/users", status_code=200)
def delete_all_user(session: SessionDep):
    result = session.exec(delete(User))
    session.commit()
    return {"deleted count": result.rowcount}
"""Elimina tutti gli utenti presenti all'interno del database"""


@router.delete("/users/{username}", status_code=200)
def delete_user(username: str, session: SessionDep):
    db_user = session.get(User, username)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    registrations = session.exec(select(Registration).where(Registration.username == username)).all()
    for registration in registrations:
        session.delete(registration)
    session.delete(db_user)
    session.commit()
    return {"deleted": True, "username": username}
"""Cancella un utente dal database in base all'username indicato cancellando tutte le registrazioni a lui associate"""
"""Restituisce errore in caso lo username indicato non sia presente nel database"""