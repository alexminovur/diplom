from datetime import date

from pydantic import BaseModel


class SScheduleUpsert(BaseModel):
    master_id: int
    work_date: date
    is_working: bool = True


class SScheduleRead(BaseModel):
    id: int
    master_id: int
    work_date: date
    is_working: bool

    model_config = {"from_attributes": True}

