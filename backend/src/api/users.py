from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.sql.annotation import Annotated

from backend.src.models.users import UserModel
from backend.src.repository.users import UserRepository
from backend.src.schemas.users import SUserCreate, SUserRead, SUserUpdate, SUserDelete

from backend.src.api.dependencies import SessionDep


router = APIRouter(
    prefix="/users",
    tags=["Пользователи"]
)


@router.post("/create",
             summary="Создать пользователя")
async def create_user(user: SUserCreate):
    user = await UserRepository.add_one(user)
    return user

@router.post("/phone",
             summary="Найти пользователя по телефону")
async def find_user_by_phone(phone: str):
    user = await UserRepository.find_by_phone(phone)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


# @router.post("/create",
#              response_model=SUserCreate,
#              summary="Создать пользователя")
# async def create_user(user: SUserCreate, session: SessionDep):
#     new_user = UserModel(
#         name=user.name,
#         email=user.email,
#         phone=user.phone,
#         role=user.role,
#         password_hash=user.password_hash,
#     )
#     session.add(new_user)
#     await session.commit()
#     await session.refresh(new_user)
#     return new_user


@router.get("/",
            response_model=list[SUserRead],
             summary="Список всех пользователей")
async def get_users(session: SessionDep):
    query = select(UserModel)
    result = await session.execute(query)
    users = result.scalars().all()
    return users


@router.get("/get/{user_id}",
            response_model=SUserRead,
             summary="Получить конкретного пользователя")
async def get_user(user_id: int, session: SessionDep):
    query = select(UserModel).where(UserModel.id == user_id)
    result = await session.execute(query)
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@router.put("/update/{user_id}",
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


@router.delete("/delete/{user_id}",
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


# @router.post("/register",
#               response_model=SUserRegister,
#               summary="Регистрация пользователя")
# async def register_user(data: SUserRegister, session: SessionDep):
#     query = select(UserModel).where(UserModel.phone == data.phone)
#     result = await session.execute(query)
#     user = result.scalars().first()
#     if user:
#         raise HTTPException(status_code=400, detail="Пользователь с этим телефоном уже существует")
#     new_user = UserModel(
#         name=data.name,
#         phone=data.phone,
#         role="client",
#     )
#     session.add(new_user)
#     await session.commit()
#     await session.refresh(new_user)
#     return {"name": new_user.name, "phone": new_user.phone}


# @router.post("/login",
#               response_model=SUserLoginResponse,
#               summary="Вход пользователя")
# async def login_user(data: SUserLogin, session: SessionDep):
#     query = select(UserModel).where(UserModel.phone == data.phone)
#     result = await session.execute(query)
#     user = result.scalars().first()
#     if not user:
#         raise HTTPException(status_code=404, detail="Пользователь не найден")
#     return {"name": user.name, "phone": user.phone}

