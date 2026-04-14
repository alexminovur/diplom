from pydantic import BaseModel, EmailStr, Field
from pydantic.config import ConfigDict
from typing import Optional, Literal, Annotated
from datetime import datetime

UserRole = Literal["client", "master", "manager", "admin"]

class SUserTest(BaseModel):
    name: Annotated[str, Field(description="Имя пользователя")]

# -------------------------
# Базовые схемы
# -------------------------

class SUserBase(BaseModel):
    name: Annotated[str, Field(...,
                               min_length=2,
                               max_length=50,
                               description="Имя пользователя")]
    email: EmailStr

# -------------------------
# Схемы для регистрации
# -------------------------

class SUserAuthRegStart(SUserBase):
    """Начало регистрации (запрос)"""
    # только имя и телефон


class SUserCreate(SUserBase):
    """Полная схема создания пользователя в БД"""
    # сюда могут попадать дополнительные поля из SUserOptionalFields
    # используем для UserRepository.add_one()
    role: UserRole = "client"

# -------------------------
# Схемы для чтения
# -------------------------

class SUserRead(SUserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# -------------------------
# Схемы для обновления/удаления
# -------------------------

class SUserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None


class SUserDelete(BaseModel):
    detail: str

# -------------------------
# Схемы для логина
# -------------------------

class SUserLogin(BaseModel):
    email: EmailStr  # вводится только телефон


class SUserLoginResponse(BaseModel):
    name: str
    email: EmailStr


# -------------------------
# Схемы для регистрации с JWT
# -------------------------

class SUserRegisterResponse(BaseModel):
    access_token: str
    user_id: int
    name: str
    role: str
