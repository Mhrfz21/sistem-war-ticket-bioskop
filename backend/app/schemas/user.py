
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Schema untuk registrasi pengguna
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


# Schema untuk login
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


# Schema respons pengguna
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Schema respons token
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
