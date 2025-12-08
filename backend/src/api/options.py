from uuid import uuid4

from backend.src.database import init_db, delete_db
from fastapi import APIRouter
from backend.src.api.dependencies import SessionDep
from backend.src.models.devices import DevicesModel


router = APIRouter(
    prefix="/specials",
    tags=["Опции"]
)

@router.post("/setup", summary="Пересоздать базу данных")
async def setup_database():
    await delete_db()
    await init_db()
    return {"detail": "База данных пересоздана."}

@router.post("/create-test-device", summary="Создать тестовый девайс")
async def create_test_device(session: SessionDep, name: str = "Тестовый девайс"):
    """
    Создаёт тестовый девайс в таблице `devices`.
    По умолчанию owner_id не назначается; серийный номер генерируется случайно.
    """
    serial = uuid4().hex[:12]
    device = DevicesModel(
        owner_id=None,
        name=name,
        brand="TestBrand",
        model="TestModel",
        serial_number=serial,
        description="Тестовый девайс (создано через /specials/create-test-device)"
    )
    session.add(device)
    await session.commit()
    await session.refresh(device)
    return {"id": device.id, "name": device.name, "serial_number": device.serial_number}