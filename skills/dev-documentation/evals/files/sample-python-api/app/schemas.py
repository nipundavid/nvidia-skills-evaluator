from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
