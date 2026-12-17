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


@router.get("/events", response_model=list[Event])
def list_events(session: SessionDep):
    return session.exec(select(Event)).all()
"""richiesta API per visualizzare l'elenco di tutti gli eventi"""


@router.get("/events/{id}", response_model=Event)
def get_event(id: int, session: SessionDep):
    event = session.get(Event, id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event
"""richiesta API per visualizzare un singolo evento in base all'id"""


@router.post("/events", response_model=Event, status_code=201)
def create_event(event: EventCreate, session: SessionDep):
    db_event = Event(
    title=event.title,
    description=event.description,
    date=normalize_utc(event.date),
    location=event.location)

    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event
"""richiesta API per creare un nuovo evento specificando nome, descrizione, data e ora(normalizzata al fuso utc) e luogo"""


@router.put("/events/{id}", response_model=Event)
def update_event(id: int, event: EventCreate, session: SessionDep):
    db_event = session.get(Event, id)
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    db_event.title = event.title
    db_event.description = event.description
    db_event.date = normalize_utc(event.date)
    db_event.location = event.location

    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event
"""richiesta API per aggiornare i dettagli di un evento (identificato dall'id)"""


@router.delete("/events", status_code=200)
def delete_all_event(session: SessionDep):
    result = session.exec(delete(Event))
    session.commit()
    return {"deleted count": result.rowcount}
"""richiesta API per cancellare tutti gli eventi, restituisce il numero di eventi cancellati"""


@router.delete("/events/{id}", status_code=200)
def delete_event(id: int, session: SessionDep):
    db_event = session.get(Event, id)
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    session.delete(db_event)
    session.commit()
    return {"deleted": True, "id": id}
"""richista API per cancellare un singolo evento in base all'id, restituisce l'id dell'evento cancellato"""


@router.post("/events/{id}/register")
def register_to_event(id: int, db_user:UserCreate , session: SessionDep, response: Response):
    db_event = session.get(Event, id)
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    user = session.get(User, db_user.username)
    if user is None:
        user = User.model_validate(db_user)
        session.add(user)
        response.status_code = 201

    registration = session.get(Registration,(db_user.username, id))
    if registration is None:
        session.add(Registration(username=db_user.username, event_id=id))
        response.status_code = 201
    session.commit()
    return {"username": db_user.username, "event_id": id}
"""subaru baracca"""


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