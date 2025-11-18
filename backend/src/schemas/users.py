from pydantic import BaseModel, EmailStr
from pydantic.fields import Field
from pydantic.config import ConfigDict
from typing import Optional, Literal

from datetime import datetime

UserRole = Literal["client", "master", "manager", "admin"]

class SUser(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    role: UserRole = "client"

class SUserCreate(SUser):
    password_hash: str

class SUserRead(SUser):
    id: int
    name: str
    email: str
    phone: Optional[str]
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class SUserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role: Optional[UserRole] = None

class SUserDelete(BaseModel):
    detail: str
