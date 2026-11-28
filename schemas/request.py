from typing import Optional

from pydantic import BaseModel, Field


class LoginSchema(BaseModel):
    username: str
    password: str


class RegisterSchema(BaseModel):
    first_name: Optional[str] = None
    username: str
    password: str = Field(min_length=3, max_length=128)


class UserSchema(BaseModel):
    first_name: Optional[str] = None
    password: Optional[str] = None
    username: Optional[str] = None
