from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date, datetime

UserRole = Literal["client", "master", "manager", "admin"]
PriorityOrder = Literal["normal", "urgent"]



class SOrderCreate(BaseModel):
    title: Optional[str] = None
    client_id: Optional[int] = None
    manager_id: Optional[int] = None
    master_id: Optional[int] = None
    device_id: Optional[int] = None
    difficult: Optional[str] = Field(default="unknown", max_length=20)
    status: Optional[str] = Field(default="new", max_length=20)
    priority: Optional[str] = Field(default="normal", max_length=20)
    description: Optional[str] = None
    priority: PriorityOrder = "normal"

    device_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    problem: Optional[str] = None

    model_config = {"from_attributes": True}

class SOrderRead(BaseModel):
    id: int
    title: Optional[str] = None
    client_id: Optional[int]
    manager_id: Optional[int]
    master_id: Optional[int]
    device_id: Optional[int]
    difficult: str
    status: str
    priority: str = "normal"
    description: Optional[str]
    priority: str
    created_at: Optional[datetime]
    completed_at: Optional[datetime]
    device_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    problem: Optional[str] = None

    model_config = {"from_attributes": True}

class SOrderUpdate(BaseModel):
    title: Optional[str] = None
    client_id: Optional[int] = None
    manager_id: Optional[int] = None
    master_id: Optional[int] = None
    device_id: Optional[int] = None
    difficult: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[PriorityOrder] = None
    completed_at: Optional[datetime] = None
    device_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    problem: Optional[str] = None

    model_config = {"from_attributes": True}


class SAssignOrder(BaseModel):
    master_id: int
    work_date: date | None = None


class SMasterLoad(BaseModel):
    master_id: int
    master_name: Optional[str] = None
    active_orders: int
    urgent_active_orders: int

