from sqlalchemy import select, update, delete
from sqlalchemy.exc import IntegrityError

from backend.src.database import new_async_session
from backend.src.schemas.users import SUserCreate, SUserUpdate, SUserBase
from backend.src.models.users import UserModel

class UserRepository:
    @classmethod
    async def add_one(cls, user_data: SUserCreate):
        """Добавление нового пользователя"""
        async with new_async_session() as session:
            user_dict = user_data.model_dump()
            user = UserModel(**user_dict)
            session.add(user)
            try:
                await session.flush()
                await session.commit()
            except IntegrityError:
                await session.rollback()
                raise
            return user

    @classmethod
    async def find_by_phone(cls, phone: str) -> UserModel | None:
        """Найти пользователя по телефону"""
        async with new_async_session() as session:
            query = select(UserModel).where(UserModel.phone == phone)
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def find_by_email(cls, email: str) -> UserModel | None:
        """Найти пользователя по почте"""
        async with new_async_session() as session:
            query = select(UserModel).where(UserModel.email == email)
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def find_by_id(cls, user_id: int) -> UserModel | None:
        """Найти пользователя по ID"""
        async with new_async_session() as session:
            query = select(UserModel).where(UserModel.id == user_id)
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def find_all(cls) -> list[SUserBase]:
        """Получить всех пользователей в виде схем"""
        async with new_async_session() as session:
            query = select(UserModel)
            result = await session.execute(query)
            users = result.scalars().all()
            return [SUserBase.model_validate(u) for u in users]

    @classmethod
    async def update_one(cls, user_id: int, update_data: SUserUpdate) -> bool:
        """Обновить пользователя по ID"""
        async with new_async_session() as session:
            query = update(UserModel).where(UserModel.id == user_id).values(**update_data.model_dump(exclude_unset=True))
            await session.execute(query)
            await session.commit()
            return True

    @classmethod
    async def delete_one(cls, user_id: int) -> bool:
        """Удалить пользователя по ID"""
        async with new_async_session() as session:
            query = delete(UserModel).where(UserModel.id == user_id)
            await session.execute(query)
            await session.commit()
            return True