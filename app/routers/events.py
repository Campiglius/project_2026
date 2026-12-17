from fastapi import  APIRouter, HTTPException, Response
from sqlmodel import  select, delete
from datetime import datetime, timezone
from app.data.db import SessionDep
from app.models.event import Event, EventCreate
from app.models.user import User, UserCreate
from app.models.registration import Registration

router = APIRouter()

def normalize_utc(dt: datetime) -> datetime:
    """Normaliziamo datetime per il fuso orario utc"""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)



@router.get("/events", response_model=list[Event])
def list_events(session: SessionDep):
    """Stampa una lista di tutti gli eventi all'interno del database con le loro informazioni"""
    return session.exec(select(Event)).all()


@router.get("/events/{id}", response_model=Event)
def get_event(id: int, session: SessionDep):
    """Stampa le informazioni di un evento nel database in base al suo id"""
    event = session.get(Event, id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event


@router.post("/events", response_model=Event, status_code=201)
def create_event(event: EventCreate, session: SessionDep):
    """Crea un evento e aggiunge le informazioni di titolo, descrizione, data normalizzata e luogo al database"""
    db_event = Event(
    title=event.title,
    description=event.description,
    date=normalize_utc(event.date),
    location=event.location)

    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event


@router.put("/events/{id}", response_model=Event)
def update_event(id: int, event: EventCreate, session: SessionDep):
    """Aggiorna l'evento con le nuove informazioni fornite,
    restituisce un errore in caso non esista l'id evento selezionato"""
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


@router.delete("/events", status_code=200)
def delete_all_event(session: SessionDep):
    """Elimina tutti gli eventi presenti all'interno del database"""
    result = session.exec(delete(Event))
    session.commit()
    return {"deleted count": result.rowcount}


@router.delete("/events/{id}", status_code=200)
def delete_event(id: int, session: SessionDep):
    """Cancella un evento dal database in base all'id indicato restituendo l'id evento,
    altrimenti restituisce errore in caso non esista l'id evento selezionato"""
    db_event = session.get(Event, id)
    if db_event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    registrations = session.exec(select(Registration).where(Registration.event_id == id)).all()
    for registration in registrations:
        session.delete(registration)
    session.delete(db_event)
    session.commit()
    return {"deleted": True, "id": id}



@router.post("/events/{id}/register")
def register_to_event(id: int, db_user:UserCreate , session: SessionDep, response: Response):
    """Registra un utente ad uno specifico evento, restituisce errore se non trova l'id evento,
    in caso non esista registrazione la crea
    In caso non esista un utente lo crea e aggiunge al database"""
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
