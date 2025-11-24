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
    phone: Optional[str]

# class SUser(BaseModel):
#     name: Annotated[str, Field(..., min_length=2, max_length=50, description="Имя пользователя")]
#     surname: Optional[str] = None
#     email: Optional[EmailStr] = None
#     phone: Optional[str] = None
#     role: UserRole = Field("client")

class SUserOptionalFields(BaseModel):
    """Опциональные поля для расширенного CRUD"""
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = "client"

# -------------------------
# Схемы для регистрации
# -------------------------

class SUserAuthRegStart(SUserBase):
    """Начало регистрации (запрос)"""
    # только имя и телефон


class SUserCreate(SUserBase, SUserOptionalFields):
    """Полная схема создания пользователя в БД"""
    # сюда могут попадать дополнительные поля из SUserOptionalFields
    # используем для UserRepository.add_one()

# -------------------------
# Схемы для чтения
# -------------------------

class SUserRead(SUserBase, SUserOptionalFields):
    id: int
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
    phone: str  # вводится только телефон


class SUserLoginResponse(BaseModel):
    name: str
    phone: str


# -------------------------
# Схемы для регистрации с JWT
# -------------------------

class SUserRegisterResponse(BaseModel):
    access_token: str
