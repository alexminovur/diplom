import uuid
from fastapi import APIRouter, HTTPException, Depends, Header
from datetime import datetime, timezone
from jose import jwt, JWTError

from backend.src.database import new_async_session
from backend.src.models import UserModel
from backend.src.models.pending_reg import PendingRegistration
from backend.src.repository.auth_service import AuthService
from backend.src.repository.users import UserRepository
from backend.src.schemas.auth import SAuthRegStart, SAuthLoginStart, SAuthTokenResponse, SAuthVerify
from backend.src.schemas.users import SUserCreate, SUserAuthRegStart, SUserRead
from backend.src.security.jwt import create_access_token, SECRET_KEY, ALGO

router = APIRouter(prefix="/auth",
                   tags=["Авторизация"])


def gen_code():
    return str(uuid.uuid4().int)[0:6]


@router.post("/login/start")
async def login_start(data: SAuthLoginStart):
    existing_user = await UserRepository.find_by_email(data.email)
    if not existing_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Отправляем email сразу
    session_id = await AuthService.send_code(data.email, existing_user.name)
    return {"session_id": session_id, "message": "Код отправлен на ваш email"}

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
        existing_user = await UserRepository.find_by_email(reg.email)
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
async def start_reg(data: SAuthRegStart):
    existing_user = await UserRepository.find_by_email(data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")

    # Отправляем email сразу
    session_id = await AuthService.send_code(data.email, data.name)
    return {"session_id": session_id, "message": "Код отправлен на ваш email"}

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
            SUserCreate(name=reg.name, email=reg.email, role="client")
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

@router.get("/me", response_model=SUserRead, summary="Текущий пользователь")
async def get_current_user(user: UserModel = Depends(_get_current_user_from_header)):
    return user