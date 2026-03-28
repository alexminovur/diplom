import uuid
from fastapi import APIRouter, HTTPException, Depends, Header
from datetime import datetime, timezone
from jose import jwt, JWTError

from backend.src.database import new_async_session
from backend.src.models import UserModel
from backend.src.models.pending_reg import PendingRegistration
from backend.src.repository.auth_service import AuthService
from backend.src.repository.users import UserRepository
from backend.src.schemas.auth import (SAuthSelectMethod,
                                      SAuthVerify, SAuthTokenResponse, SAuthLoginStart)
from backend.src.schemas.users import SUserCreate, SUserAuthRegStart, SUserRead
from backend.src.security.jwt import create_access_token, SECRET_KEY, ALGO

router = APIRouter(prefix="/api/auth",
                   tags=["Авторизация"])


def gen_code():
    return str(uuid.uuid4().int)[0:6]


@router.post("/login/start")
async def login_start(data: SAuthLoginStart):
    existing_user = await UserRepository.find_by_phone(data.phone)
    if not existing_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    session_id = await AuthService.send_code(phone=data.phone, name="", method="sms")  # по умолчанию sms
    return {"session_id": session_id}


@router.post("/login/select-method")
async def select_method(data: SAuthSelectMethod):
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        now = datetime.now(timezone.utc)

        # if reg.last_sent_at and (now - reg.last_sent_at).total_seconds() < 1:
        #     raise HTTPException(429, "Попробуйте снова через пару секунд")

        reg.method = data.method
        reg.last_sent_at = now

        await session.commit()

    if data.method == "sms":
        print("FAKE SMS:", reg.code)
        return {"detail": "СМС отправлено (фейк)"}

    if data.method == "telegram":
        return {"deeplink": f"https://t.me/<YOUR_BOT_USERNAME>?start={data.session_id}"}


@router.post("/login/verify", response_model=SAuthTokenResponse)
async def login_verify(data: SAuthVerify):
    # проверяем код
    is_ok = await AuthService.verify_code(data.session_id, data.code)
    if not is_ok:
        raise HTTPException(400, "Неверный код")

    # достаём PendingRegistration
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        # на логине не создаём пользователя — ищем существующего
        existing_user = await UserRepository.find_by_phone(reg.phone)
        if not existing_user:
            # удаляем сессию и сообщаем, что пользователь не найден
            await session.delete(reg)
            await session.commit()
            raise HTTPException(404, "Пользователь не найден")

        # удаляем сессию
        await session.delete(reg)
        await session.commit()

        token = create_access_token(existing_user.id)
        return SAuthTokenResponse(
            access_token=token,
            user_id=existing_user.id,
            name=existing_user.name,
            role=existing_user.role
        )

@router.post("/register/start")
async def start_reg(data: SUserAuthRegStart):

    existing_user = await UserRepository.find_by_phone(data.phone)
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким телефоном уже существует")

    session_id = await AuthService.send_code(phone=data.phone, name=data.name, method="sms")  # по умолчанию sms
    return {"session_id": session_id}


@router.post("/register/select-method")
async def select_method(data: SAuthSelectMethod):
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        now = datetime.now(timezone.utc)

        if reg.last_sent_at and (now - reg.last_sent_at).total_seconds() < 1:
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
    # проверяем код
    is_ok = await AuthService.verify_code(data.session_id, data.code)
    if not is_ok:
        raise HTTPException(400, "Неверный код")

    # достаём PendingRegistration
    async with new_async_session() as session:
        reg = await session.get(PendingRegistration, data.session_id)
        if not reg:
            raise HTTPException(404, "Сессия не найдена")

        # создаём пользователя только здесь
        user = await UserRepository.add_one(
            SUserCreate(name=reg.name, phone=reg.phone, role="client")
        )

        # удаляем сессию
        await session.delete(reg)
        await session.commit()

        token = create_access_token(user.id)
        return SAuthTokenResponse(
            access_token=token,
            user_id=user.id,
            name=user.name,
            role=user.role
        )

async def _get_current_user_from_header(authorization: str | None = Header(None)) -> UserModel:
    """
    Парсит Authorization заголовок, декодирует JWT и возвращает пользователя из БД.
    Бросает HTTPException(401) при отсутствии/некорректном токене.
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGO])
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        user_id = int(sub)
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    async with new_async_session() as session:
        user = await session.get(UserModel, user_id)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user


@router.get("/me", response_model=SUserRead, summary="Текущий пользователь")
async def get_current_user(user: UserModel = Depends(_get_current_user_from_header)):
    return user