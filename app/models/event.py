from sqlmodel import SQLModel, Field
from datetime import datetime


class Event(SQLModel, table=True):
    id: int = Field(primary_key=True)
    date: datetime