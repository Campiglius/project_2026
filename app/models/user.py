from sqlmodel import SQLModel, Field

class UserBase(SQLModel):
    username: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1)
    email: str = Field(regex=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

class User(UserBase, table=True):
    username: str = Field(primary_key=True)

class UserCreate(UserBase):
    pass