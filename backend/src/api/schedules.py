from datetime import date

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from backend.src.api.dependencies import SessionDep
from backend.src.models.schedules import ScheduleModel
from backend.src.models.users import UserModel
from backend.src.schemas.schedules import SScheduleRead, SScheduleUpsert

router = APIRouter(prefix="/schedules", tags=["Расписание"])


@router.post("/upsert", response_model=SScheduleRead, summary="Создать/обновить рабочий день мастера")
async def upsert_schedule(data: SScheduleUpsert, session: SessionDep):
    master = await session.get(UserModel, data.master_id)
    if not master or master.role != "master":
        raise HTTPException(status_code=404, detail="Мастер не найден")

    query = select(ScheduleModel).where(
        ScheduleModel.master_id == data.master_id,
        ScheduleModel.work_date == data.work_date,
    )
    result = await session.execute(query)
    schedule = result.scalars().first()

    if schedule:
        schedule.is_working = data.is_working
    else:
        schedule = ScheduleModel(
            master_id=data.master_id,
            work_date=data.work_date,
            is_working=data.is_working,
        )
        session.add(schedule)

    await session.commit()
    await session.refresh(schedule)
    return schedule


@router.get("/master/{master_id}", response_model=list[SScheduleRead], summary="Расписание мастера")
async def get_master_schedule(master_id: int, session: SessionDep):
    query = select(ScheduleModel).where(ScheduleModel.master_id == master_id).order_by(ScheduleModel.work_date)
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/day/{work_date}", response_model=list[SScheduleRead], summary="Кто работает в конкретную дату")
async def get_day_schedule(work_date: date, session: SessionDep):
    query = select(ScheduleModel).where(
        ScheduleModel.work_date == work_date,
        ScheduleModel.is_working.is_(True),
    )
    result = await session.execute(query)
    return result.scalars().all()

