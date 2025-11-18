from pydantic import BaseModel, EmailStr
from typing import Optional

class UserSchema(BaseModel):
    name: str
    email: EmailStr

class UserCreateSchema(UserSchema):
    pass

class UserGetSchema(UserSchema):
    id: int
    class Config:
        from_attributes = True

class UserDeleteSchema(UserSchema):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

class UserUpdateShema(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
