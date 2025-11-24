from fastapi import APIRouter
from backend.src.database import init_db, delete_db


router = APIRouter(
    prefix="/specials",
    tags=["Опции"]
)

@router.post("/setup", summary="Пересоздать базу данных")
async def setup_database():
    await delete_db()
    await init_db()
    return {"detail": "База данных пересоздана."}