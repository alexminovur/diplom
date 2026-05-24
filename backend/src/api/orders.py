from datetime import date, datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import selectinload

from src.api.auth import get_current_user
from src.api.dependencies import SessionDep
from src.models.devices import DevicesModel
from src.models.order_metrics import OrderMetricsModel
from src.models.orders import OrderModel, OrderStatus, normalize_order_status
from src.models.schedules import ScheduleModel
from src.models.users import UserModel
from src.schemas.orders import (
    SAssignOrder,
    SMasterLoad,
    SOrderCreate,
    SOrderRead,
    SOrderStatusUpdate,
    SOrderUpdate,
)
from src.repository.auth_service import AuthService

router = APIRouter(
    prefix="/orders",
    tags=["Заказы"]
)

ACTIVE_STATUSES = {
    OrderStatus.NEW.value,
    OrderStatus.DIAGNOSTICS.value,
    OrderStatus.AWAITING_APPROVAL.value,
    OrderStatus.AWAITING_PARTS.value,
    OrderStatus.IN_REPAIR.value,
    OrderStatus.READY_FOR_PICKUP.value,
}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


async def _normalize_id(value: Optional[int]) -> Optional[int]:
    """
    Преобразует часто встречающийся от frontend 0 в None.
    """
    if value is None:
        return None
    try:
        v = int(value)
    except Exception:
        return None
    return None if v == 0 else v


async def _safe_get_id_or_none(session, model, obj_id: Optional[int]) -> Optional[int]:
    """
    Возвращает obj_id если запись существует, иначе None.
    Не бросает исключений — делаем связь "мягкой".
    """
    if obj_id is None:
        return None
    obj = await session.get(model, obj_id)
    return obj_id if obj else None


async def _get_or_create_metrics(session, order: OrderModel) -> OrderMetricsModel:
    query = select(OrderMetricsModel).where(OrderMetricsModel.order_id == order.id)
    result = await session.execute(query)
    metrics = result.scalars().first()
    if metrics:
        return metrics

    metrics = OrderMetricsModel(
        order_id=order.id,
        master_id=order.master_id,
        created_at=order.created_at,
    )
    session.add(metrics)
    return metrics


def _apply_completed_state(order: OrderModel, metrics: OrderMetricsModel) -> None:
    completed_at = order.completed_at or utcnow()
    order.completed_at = completed_at
    metrics.completed_at = completed_at
    metrics.time_to_complete = int((completed_at - metrics.created_at).total_seconds())


@router.post("/create", response_model=SOrderRead, summary="Создать заказ")
async def create_order(
    data: SOrderCreate,
    session: SessionDep,
    current_user: UserModel = Depends(get_current_user)  # Добавляем текущего пользователя
):
    """
    Создаёт заказ. Принимает client_id как query параметр (опционально).
    Если client_id передан в query — он переопределяет client_id из тела запроса.
    """

    client_id = await _normalize_id(data.client_id)
    client_id = await _safe_get_id_or_none(session, UserModel, client_id)
    if client_id is None:
        client_id = current_user.id

    # Нормализуем возможные 0 -> None
    manager_id = await _normalize_id(data.manager_id)
    master_id = await _normalize_id(data.master_id)
    device_id = await _normalize_id(data.device_id)

    # Если передан несуществующий id — просто сохраним как NULL (None)
    manager_id = await _safe_get_id_or_none(session, UserModel, manager_id)
    master_id = await _safe_get_id_or_none(session, UserModel, master_id)
    device_id = await _safe_get_id_or_none(session, DevicesModel, device_id)

    # Вариант B: если device_id не передан, но пришли данные об устройстве — создаём запись
    if device_id is None and (data.device_type or data.brand or data.model):
        name = data.device_type or (f"{(data.brand or '').strip()} {(data.model or '').strip()}".strip() or "device")
        new_device = DevicesModel(
            owner_id=client_id,
            name=name,
            brand=data.brand,
            model=data.model,
            description=None,
        )
        session.add(new_device)
        await session.flush()
        device_id = new_device.id

    normalized_status = normalize_order_status(data.status) or OrderStatus.NEW.value

    new_order = OrderModel(
        title=data.title,
        client_id=client_id,
        manager_id=manager_id,
        master_id=master_id,
        device_id=device_id,
        difficult=data.difficult or "unknown",
        status=normalized_status,
        priority=data.priority or "normal",
        description=data.description,
    )
    session.add(new_order)

    await session.flush()

    metrics = OrderMetricsModel(
        order_id=new_order.id,
        master_id=master_id,
        created_at=new_order.created_at,
    )
    if master_id is not None:
        metrics.assigned_at = new_order.created_at
        metrics.time_to_assign = 0
    if new_order.status == OrderStatus.COMPLETED.value:
        _apply_completed_state(new_order, metrics)
    session.add(metrics)

    await session.commit()
    await session.refresh(new_order)
    return new_order


@router.get(
    "/assignment/candidates",
    response_model=List[SMasterLoad],
    summary="Подобрать мастеров по дате с учетом загрузки",
)
async def assignment_candidates(
    session: SessionDep,
    work_date: date = Query(..., description="Дата назначения"),
):
    masters_query = (
        select(UserModel)
        .join(ScheduleModel, ScheduleModel.master_id == UserModel.id)
        .where(
            UserModel.role == "master",
            ScheduleModel.work_date == work_date,
            ScheduleModel.is_working.is_(True),
        )
    )
    masters_result = await session.execute(masters_query)
    masters = masters_result.scalars().all()
    if not masters:
        return []

    master_ids = [m.id for m in masters]
    loads_query = (
        select(
            OrderModel.master_id,
            func.count(OrderModel.id).label("active_orders"),
            func.coalesce(
                func.sum(
                    case((OrderModel.priority == "urgent", 1), else_=0)
                ),
                0,
            ).label("urgent_active_orders"),
        )
        .where(
            OrderModel.master_id.in_(master_ids),
            OrderModel.status.in_(ACTIVE_STATUSES),
        )
        .group_by(OrderModel.master_id)
    )
    loads_result = await session.execute(loads_query)
    load_by_master = {
        row.master_id: {
            "active_orders": int(row.active_orders or 0),
            "urgent_active_orders": int(row.urgent_active_orders or 0),
        }
        for row in loads_result
    }

    items = [
        SMasterLoad(
            master_id=master.id,
            master_name=master.name,
            active_orders=load_by_master.get(master.id, {}).get("active_orders", 0),
            urgent_active_orders=load_by_master.get(master.id, {}).get("urgent_active_orders", 0),
        )
        for master in masters
    ]
    items.sort(key=lambda x: (x.urgent_active_orders, x.active_orders, x.master_id))
    return items


@router.post("/{order_id}/assign", response_model=SOrderRead, summary="Назначить заявку мастеру вручную")
async def assign_order(
    order_id: int,
    data: SAssignOrder,
    session: SessionDep,
):
    order_query = select(OrderModel).where(OrderModel.id == order_id)
    order_result = await session.execute(order_query)
    order = order_result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    master = await session.get(UserModel, data.master_id)
    if not master or master.role != "master":
        raise HTTPException(status_code=404, detail="Мастер не найден")

    target_date = data.work_date or date.today()
    schedule_query = select(ScheduleModel).where(
        ScheduleModel.master_id == data.master_id,
        ScheduleModel.work_date == target_date,
        ScheduleModel.is_working.is_(True),
    )
    schedule_result = await session.execute(schedule_query)
    schedule = schedule_result.scalars().first()
    if not schedule:
        raise HTTPException(status_code=400, detail="Мастер не работает в выбранную дату")

    order.master_id = master.id
    if order.status == OrderStatus.NEW.value:
        order.status = OrderStatus.DIAGNOSTICS.value

    metrics = await _get_or_create_metrics(session, order)
    assigned_at = utcnow()
    metrics.master_id = master.id
    metrics.assigned_at = assigned_at
    metrics.time_to_assign = int((assigned_at - metrics.created_at).total_seconds())

    await session.commit()
    await session.refresh(order)
    return order


@router.get("/", response_model=List[SOrderRead], summary="Список всех заказов")
async def list_orders(session: SessionDep):
    query = select(OrderModel).options(selectinload(OrderModel.device))
    result = await session.execute(query)
    orders = result.scalars().all()

    enriched_orders = []
    for order in orders:
        enriched_order = SOrderRead(
            id=order.id,
            title=order.title,
            client_id=order.client_id,
            client_email=(await session.get(UserModel, order.client_id)).email if order.client_id and await session.get(UserModel, order.client_id) else None,
            manager_id=order.manager_id,
            master_id=order.master_id,
            device_id=order.device_id,
            difficult=order.difficult,
            status=order.status,
            priority=order.priority,
            description=order.description,
            created_at=order.created_at,
            completed_at=order.completed_at,
            device_type=order.device.name if order.device else None,
            brand=order.device.brand if order.device else None,
            model=order.device.model if order.device else None,
            problem=order.problem,
        )
        enriched_orders.append(enriched_order)

    return enriched_orders


@router.get("/getOrders/{order_id}", response_model=SOrderRead, summary="Получить заказ по id")
async def get_order(order_id: int, session: SessionDep):
    query = select(OrderModel).options(selectinload(OrderModel.device)).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    enriched_order = SOrderRead(
        id=order.id,
        title=order.title,
        client_id=order.client_id,
        client_email=(await session.get(UserModel, order.client_id)).email if order.client_id and await session.get(UserModel, order.client_id) else None,
        manager_id=order.manager_id,
        master_id=order.master_id,
        device_id=order.device_id,
        difficult=order.difficult,
        status=order.status,
        priority=order.priority,
        description=order.description,
        created_at=order.created_at,
        completed_at=order.completed_at,
        device_type=order.device.name if order.device else None,
        brand=order.device.brand if order.device else None,
        model=order.device.model if order.device else None,
        problem=order.problem,
    )
    return enriched_order


@router.put("/update/{order_id}", response_model=SOrderRead, summary="Обновить заказ")
async def update_order(order_id: int, update: SOrderUpdate, session: SessionDep):
    query = select(OrderModel).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    old_status = order.status
    payload = update.model_dump(exclude_unset=True)

    # Нормализуем и делаем "мягкие" связи
    if "client_id" in payload:
        payload["client_id"] = await _normalize_id(payload.get("client_id"))
        payload["client_id"] = await _safe_get_id_or_none(session, UserModel, payload.get("client_id"))
    if "manager_id" in payload:
        payload["manager_id"] = await _normalize_id(payload.get("manager_id"))
        payload["manager_id"] = await _safe_get_id_or_none(session, UserModel, payload.get("manager_id"))
    if "master_id" in payload:
        payload["master_id"] = await _normalize_id(payload.get("master_id"))
        payload["master_id"] = await _safe_get_id_or_none(session, UserModel, payload.get("master_id"))
    if "device_id" in payload:
        payload["device_id"] = await _normalize_id(payload.get("device_id"))
        payload["device_id"] = await _safe_get_id_or_none(session, DevicesModel, payload.get("device_id"))

    # Если в апдейте пришли данные об устройстве, но device_id не указан — создаём устройство
    if ("device_id" not in payload or payload.get("device_id") is None) and (
        payload.get("device_type") or payload.get("brand") or payload.get("model")
    ):
        name = payload.get("device_type") or f"{(payload.get('brand') or '').strip()} {(payload.get('model') or '').strip()}".strip() or "device"
        new_device = DevicesModel(
            owner_id=order.client_id,
            name=name,
            brand=payload.get("brand"),
            model=payload.get("model"),
            description=None,
        )
        session.add(new_device)
        await session.flush()
        payload["device_id"] = new_device.id

    # Удаляем временные поля device_type/brand/model из payload, чтобы не пытаться записать их в OrderModel
    for tmp in ("device_type", "brand", "model"):
        if tmp in payload:
            payload.pop(tmp, None)

    if "status" in payload:
        status_value = payload.get("status")
        if status_value is None:
            payload.pop("status", None)
        else:
            payload["status"] = normalize_order_status(status_value)
            if payload["status"] == OrderStatus.COMPLETED.value and not payload.get("completed_at"):
                payload["completed_at"] = utcnow()

    # Диагностика/выявленная проблема мастером хранится отдельно от client description.
    if "problem" in payload and payload.get("problem") == "":
        payload["problem"] = None

    for key, value in payload.items():
        setattr(order, key, value)

    metrics = await _get_or_create_metrics(session, order)
    if "master_id" in payload and payload.get("master_id") is not None:
        assigned_at = utcnow()
        metrics.master_id = payload["master_id"]
        metrics.assigned_at = assigned_at
        metrics.time_to_assign = int((assigned_at - metrics.created_at).total_seconds())

    if order.status == OrderStatus.COMPLETED.value and old_status != OrderStatus.COMPLETED.value:
        _apply_completed_state(order, metrics)

    await session.commit()
    await session.refresh(order)
    return order


@router.patch("/{order_id}/status", response_model=SOrderRead, summary="Изменить статус заказа")
async def update_order_status(
    order_id: int,
    data: SOrderStatusUpdate,
    session: SessionDep,
):
    query = select(OrderModel).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    old_status = order.status
    new_status = normalize_order_status(data.status) or OrderStatus.NEW.value
    order.status = new_status

    metrics = await _get_or_create_metrics(session, order)
    if new_status == OrderStatus.COMPLETED.value and old_status != OrderStatus.COMPLETED.value:
        _apply_completed_state(order, metrics)

    await session.commit()
    await session.refresh(order)
    return order


@router.post("/{order_id}/notify-ready", response_model=SOrderRead, summary="Уведомить клиента, что заказ готов к выдаче")
async def notify_ready(
    order_id: int,
    session: SessionDep,
    set_ready: bool = Query(False, description="Если true, перевести заказ в ready_for_pickup"),
):
    query = select(OrderModel).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    client = await session.get(UserModel, order.client_id) if order.client_id else None
    if not client or not getattr(client, 'email', None):
        raise HTTPException(status_code=400, detail="У клиента нет email для уведомления")

    # Optionally set status
    if set_ready:
        old_status = order.status
        order.status = OrderStatus.READY_FOR_PICKUP.value
        metrics = await _get_or_create_metrics(session, order)
        # no metrics change here other than status

    # Send email (non-blocking tolerant)
    # Use existing AuthService to send notification
    try:
        AuthService.send_ready_notification(client.email, getattr(client, 'name', ''), order.id, order.title or "")
    except Exception:
        # AuthService already handles errors internally; ignore here
        pass

    await session.commit()
    await session.refresh(order)
    return order


@router.delete("/delete/{order_id}", summary="Удалить заказ (физически)")
async def delete_order(order_id: int, session: SessionDep):
    query = select(OrderModel).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    await session.delete(order)
    await session.commit()
    return {"detail": "Заказ удалён"}


@router.post("/cancel/{order_id}", response_model=SOrderRead, summary="Отменить заказ (пометить как cancelled)")
async def cancel_order(order_id: int, session: SessionDep):
    query = select(OrderModel).where(OrderModel.id == order_id)
    result = await session.execute(query)
    order = result.scalars().first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    order.status = OrderStatus.CANCELLED.value
    await session.commit()
    await session.refresh(order)
    return order

@router.get("/by-user/{user_id}", response_model=List[SOrderRead], summary="Список заказов конкретного пользователя")
async def list_orders_for_user(user_id: int, session: SessionDep):
    """
    Возвращает все заказы, где user_id совпадает с client_id, manager_id или master_id.
    """
    query = select(OrderModel).where(
        or_(
            OrderModel.client_id == user_id,
            OrderModel.manager_id == user_id,
            OrderModel.master_id == user_id,
        )
    )
    result = await session.execute(query)
    orders = result.scalars().all()
    return orders

# @router.get("/my", response_model=List[SOrderRead], summary="Список заказов текущего пользователя")
# async def list_my_orders(session: SessionDep, current_user: UserModel = Depends(get_current_user)):
#     """
#     Возвращает все заказы текущего пользователя.
#     """
#     query = select(OrderModel).where(
#         or_(
#             OrderModel.client_id == current_user.id,
#             OrderModel.manager_id == current_user.id,
#             OrderModel.master_id == current_user.id,
#         )
#     )
#     result = await session.execute(query)
#     orders = result.scalars().all()
#     return orders


@router.get("/my", response_model=List[SOrderRead], summary="Список заказов текущего пользователя")
async def list_my_orders(session: SessionDep, current_user: UserModel = Depends(get_current_user)):
    """
    Возвращает все заказы текущего пользователя с информацией об устройстве.
    """
    query = (
        select(OrderModel)
        .options(selectinload(OrderModel.device))  # Загружаем данные устройства
        .where(
            or_(
                OrderModel.client_id == current_user.id,
                OrderModel.manager_id == current_user.id,
                OrderModel.master_id == current_user.id,
            )
        )
    )

    result = await session.execute(query)
    orders = result.scalars().all()

    # Обогащаем заказы данными устройства
    enriched_orders = []
    for order in orders:
        enriched_order = SOrderRead(
            id=order.id,
            title=order.title,
            client_id=order.client_id,
                client_email=(await session.get(UserModel, order.client_id)).email if order.client_id and await session.get(UserModel, order.client_id) else None,
                manager_id=order.manager_id,
            master_id=order.master_id,
            device_id=order.device_id,
            difficult=order.difficult,
            status=order.status,
            priority=order.priority,
            description=order.description,
            created_at=order.created_at,
            completed_at=order.completed_at,
            device_type=order.device.name if order.device else None,
            brand=order.device.brand if order.device else None,
            model=order.device.model if order.device else None,
            problem=order.problem,
        )
        enriched_orders.append(enriched_order)

    return enriched_orders