from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date, datetime

from src.models.orders import OrderStatus

UserRole = Literal["client", "master", "manager", "admin"]
PriorityOrder = Literal["normal", "urgent"]


class SOrderCreate(BaseModel):
    title: Optional[str] = None
    client_id: Optional[int] = None
    manager_id: Optional[int] = None
    master_id: Optional[int] = None
    device_id: Optional[int] = None
    difficult: Optional[str] = Field(default="unknown", max_length=20)
    status: OrderStatus = OrderStatus.NEW
    priority: PriorityOrder = "normal"
    description: Optional[str] = None

    device_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    problem: Optional[str] = None

    model_config = {"from_attributes": True}


class SOrderRead(BaseModel):
    id: int
    title: Optional[str] = None
    client_id: Optional[int]
    client_email: Optional[str] = None
    manager_id: Optional[int]
    master_id: Optional[int]
    device_id: Optional[int]
    difficult: str
    status: OrderStatus
    priority: PriorityOrder = "normal"
    total_price: float = 0.0
    description: Optional[str]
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
    status: Optional[OrderStatus] = None
    priority: Optional[PriorityOrder] = None
    description: Optional[str] = None
    completed_at: Optional[datetime] = None
    device_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    problem: Optional[str] = None

    model_config = {"from_attributes": True}


class SOrderStatusUpdate(BaseModel):
    status: OrderStatus

    model_config = {"from_attributes": True}


class SAssignOrder(BaseModel):
    master_id: int
    work_date: date | None = None


class SMasterLoad(BaseModel):
    master_id: int
    master_name: Optional[str] = None
    active_orders: int
    urgent_active_orders: int

