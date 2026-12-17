from fastapi import  APIRouter, HTTPException
from sqlmodel import  select, delete
from datetime import datetime, timezone
from app.data.db import SessionDep
from app.models.user import User, UserCreate
from app.models.registration import Registration

router = APIRouter()

def normalize_utc(dt: datetime) -> datetime:
    """Normaliziamo datetime per il fuso orario utc"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)



@router.get("/users", response_model=list[User])
def list_users(session: SessionDep):
    """Stampa una lista di tutti gli utenti all'interno del database con le loro informazioni"""

    return session.exec(select(User)).all()


@router.get("/users/{username}", response_model=User, status_code=200)
def get_user(username: str, session: SessionDep):
    """Stampa le informazioni di un singolo utente nel database in base al suo username"""

    user = session.get(User, username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/users", response_model=User, status_code=201)
def create_user(user: UserCreate, session: SessionDep):
    """Aggiunge un utente e le sue informazioni al database, restituendo un errore in caso l'username inserito sia già presente"""

    if session.get(User, user.username) is not None:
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
    """Elimina tutti gli utenti presenti all'interno del database"""

    result = session.exec(delete(User))
    session.commit()
    return {"deleted count": result.rowcount}


@router.delete("/users/{username}", status_code=200)
def delete_user(username: str, session: SessionDep):
    """Cancella un utente dal database in base all'username indicato cancellando tutte le registrazioni a lui associate"""

    db_user = session.get(User, username)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    """Restituisce errore in caso di utente non esistente nel database"""

    registrations = session.exec(select(Registration).where(Registration.username == username)).all()
    for registration in registrations:
        session.delete(registration)
    session.delete(db_user)
    session.commit()
    return {"deleted": True, "username": username}
