from urllib import request

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.sql.annotation import Annotated

from backend.src.models.users import UserModel
from backend.src.schemas.users import SUserCreate, SUserRead, SUserUpdate, SUserDelete

from backend.src.api.dependencies import SessionDep
from backend.src.database import engine, Model
from backend.src.database import init_db, delete_db


router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.post("/setup")
async def setup_database():
    await init_db()
    await delete_db()
    return {"detail": "База данных удалена и пересоздана."}



@router.post("/",
             response_model=SUserRead,
             summary="Создать пользователя")
async def create_user(user: SUserCreate, session: SessionDep):
    new_user = UserModel(
        name=user.name,
        email=user.email,
        phone=user.phone,
        role=user.role,
        password_hash=user.password_hash,
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


@router.get("/",
            response_model=list[SUserRead],
             summary="Список всех пользователей")
async def get_users(session: SessionDep):
    query = select(UserModel)
    result = await session.execute(query)
    users = result.scalars().all()
    return users


@router.get("/{user_id}",
            response_model=SUserRead,
             summary="Получить конкретного пользователя")
async def get_user(user_id: int, session: SessionDep):
    query = select(UserModel).where(UserModel.id == user_id)
    result = await session.execute(query)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@router.put("/{user_id}",
            response_model=SUserRead,
             summary="Обновить пользователя")
async def update_user(user_id: int, user_update: SUserUpdate, session: SessionDep):
    query = select(UserModel).where(UserModel.id == user_id)
    result = await session.execute(query)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    for key, value in user_update.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    await session.commit()
    await session.refresh(user)
    return user


@router.delete("/{user_id}",
               response_model=SUserDelete,
               summary="Удалить пользователя")
async def delete_user(user_id: int, session: SessionDep):
    query = select(UserModel).where(UserModel.id == user_id)
    result = await session.execute(query)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    user.is_active = False
    await session.commit()
    await session.refresh(user)
    return {"detail": "Пользователь деактивирован"}
