import uuid
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from datetime import datetime, timezone

from backend.src.database import new_async_session
from backend.src.models.pending_reg import PendingRegistration
from backend.src.models.users import UserModel
from backend.src.repository.auth_service import AuthService
from backend.src.repository.users import UserRepository
from backend.src.schemas.auth import (SAuthRegStart, SAuthSelectMethod,
                                      SAuthVerify, SAuthTokenResponse)
from backend.src.schemas.users import SUserCreate, SUserAuthRegStart
from backend.src.security.jwt import create_access_token

router = APIRouter(prefix="/auth",
                   tags=["Авторизация"])


def gen_code():
    return str(uuid.uuid4().int)[0:6]


@router.post("/register/start")
async def start_reg(data: SUserAuthRegStart):

    existing_user = await UserRepository.find_by_phone(data.phone)
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким телефоном уже существует")

    print(data.model_dump())
    user = await UserRepository.add_one(SUserCreate(**data.model_dump()))

    # 3. Создаем сессию для подтверждения (код SMS/Telegram)
    session_id = await AuthService.send_code(phone=user.phone, name=user.name, method="sms")  # по умолчанию sms
    return {"session_id": session_id}


@router.post("/register/select-method")
async def select_method(data: SAuthSelectMethod):
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        now = datetime.now(timezone.utc)

        if reg.last_sent_at and (now - reg.last_sent_at).total_seconds() < 5:
            raise HTTPException(429, "Попробуйте снова через 5 секунд")

        reg.method = data.method
        reg.last_sent_at = now

        await session.commit()

    if data.method == "sms":
        print("FAKE SMS:", reg.code)
        return {"detail": "СМС отправлено (фейк)"}

    if data.method == "telegram":
        return {"deeplink": f"https://t.me/<YOUR_BOT_USERNAME>?start={data.session_id}"}


@router.post("/register/verify", response_model=SAuthTokenResponse)
async def verify(data: SAuthVerify):
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        if reg.code != data.code:
            reg.attempts += 1
            await session.commit()
            raise HTTPException(400, "Неверный код")

        # создаём пользователя
        user = UserModel(
            name=reg.name,
            phone=reg.phone,
            role="client",
        )
        session.add(user)
        await session.commit()

        token = create_access_token(user.id)

        # удаляем сессию
        await session.delete(reg)
        await session.commit()

        return SAuthTokenResponse(access_token=token)