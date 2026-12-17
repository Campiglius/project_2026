from fastapi import  APIRouter, HTTPException, Response
from sqlmodel import  select, delete
from app.models.event import Event, EventCreate



@router.get("/events", response_model=list[Event])
def list_events(session: SessionDep):
    return session.exec(select(Event)).all()
"""richiesta API per visualizzare l'elenco di tutti gli eventi"""