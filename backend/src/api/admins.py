from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.src.database import get_db
from backend.src.schemas import users as user_schemas

router = APIRouter(prefix="/admins", tags=["Users"])

@router.get("/", response_model=list[user_schemas.UserRead])
async def get_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(backend.src.models.users.User.__table__.select())
    users = result.scalars().all()
    return users
