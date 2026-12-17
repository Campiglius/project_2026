from sqlmodel import SQLModel, Field
from datetime import datetime

class EventBase(SQLModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)
    date: datetime
    location: str = Field(min_length=1)

class Event(EventBase, table=True):
    id: int | None = Field(default= None, primary_key=True)

class EventCreate(EventBase):
    pass