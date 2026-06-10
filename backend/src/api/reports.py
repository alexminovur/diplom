from __future__ import annotations

import tempfile
import zipfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from src.api.auth import get_current_user
from src.api.dependencies import SessionDep
from src.models.users import UserModel
from src.repository.reports import ReportRepository
from src.schemas.reports import SReportGenerate, SReportRead
from datetime import date, datetime, time, timezone
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from src.models.orders import OrderModel, OrderStatus, normalize_order_status
from src.models.order_components import OrderComponentsModel


router = APIRouter(
    prefix="/reports",
    tags=["Отчеты"],
)


def _allow_report_type(current_user: UserModel, report_type: str) -> None:
    if current_user.role == "admin":
        return
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    if report_type not in {"finance", "orders", "clients"}:
        raise HTTPException(status_code=403, detail="Менеджеру недоступен этот тип отчета")


def _report_filename(report_type: str, report_format: str, start_date, end_date) -> str:
    return f"report_{report_type}_{start_date.isoformat()}_{end_date.isoformat()}.{report_format}"


@router.post("/generate", summary="Сформировать отчет")
async def generate_report(
    data: SReportGenerate,
    session: SessionDep,
    current_user: UserModel = Depends(get_current_user),
):
    _allow_report_type(current_user, data.report_type)

    generated = await ReportRepository.generate_reports(
        session=session,
        created_by=current_user.id,
        request=data,
    )

    if len(generated) == 1:
        item = generated[0]
        return FileResponse(
            path=str(item.path),
            filename=_report_filename(data.report_type, item.record.file_format, data.start_date, data.end_date),
            media_type="application/octet-stream",
        )

    zip_name = f"report_{data.report_type}_{data.start_date.isoformat()}_{data.end_date.isoformat()}.zip"
    tmp_dir = Path(tempfile.gettempdir()) / "diplom_reports"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    zip_path = tmp_dir / zip_name

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in generated:
            archive.write(item.path, arcname=item.path.name)

    return FileResponse(
        path=str(zip_path),
        filename=zip_name,
        media_type="application/zip",
        background=BackgroundTask(lambda: zip_path.unlink(missing_ok=True)),
    )


@router.get("/history", response_model=list[SReportRead], summary="История отчетов")
async def report_history(
    session: SessionDep,
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail="Недостаточно прав")

    reports = await ReportRepository.list_reports(session, current_user)
    return [
        ReportRepository.to_schema(report, download_url=f"/api/reports/{report.id}/download")
        for report in reports
    ]


@router.get("/{report_id}/download", summary="Скачать отчет")
async def download_report(
    report_id: int,
    session: SessionDep,
    current_user: UserModel = Depends(get_current_user),
):
    report = await ReportRepository.get_report(session, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Отчет не найден")

    if current_user.role != "admin" and report.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Недостаточно прав")

    file_path = Path(report.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл отчета не найден")

    filename = file_path.name
    media_type = "application/octet-stream"
    if report.file_format == "pdf":
        media_type = "application/pdf"
    elif report.file_format == "xlsx":
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif report.file_format == "csv":
        media_type = "text/csv"

    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type=media_type,
    )


@router.delete("/{report_id}", summary="Удалить отчет")
async def delete_report(
    report_id: int,
    session: SessionDep,
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав")

    report = await ReportRepository.get_report(session, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Отчет не найден")

    await ReportRepository.delete_report(session, report)
    return {"detail": "Отчет удален"}


@router.get("/debug", summary="Debug: показать содержимое формируемого документа (JSON)")
async def debug_report(
    report_type: str,
    start_date: date,
    end_date: date,
    session: SessionDep,
):
    """Возвращает JSON-представление документа отчёта без его сохранения — удобно для отладки пустых строк.

    Этот debug-эндпоинт специально не требует авторизации — он предназначен для локальной отладки.
    """

    doc = await ReportRepository.build_document(
        session=session,
        report_type=report_type,
        start_date=start_date,
        end_date=end_date,
        include_statistics=True,
        include_charts=False,
    )

    return {
        "title": doc.title,
        "period": doc.period,
        "summary": [{"label": s.label, "value": s.value} for s in doc.summary],
        "tables": [
            {"title": t.title, "headers": t.headers, "rows": [[str(c) for c in row] for row in t.rows]} for t in doc.tables
        ],
    }


@router.get("/debug/detailed", summary="Debug: детальная информация о заказах и выручке")
async def debug_detailed(
    report_type: str,
    start_date: date,
    end_date: date,
    session: SessionDep,
):
    """Детальный debug — показывает все заказы, компоненты и вычисления выручки."""
    
    def _utc_start(day: date):
        return datetime.combine(day, time.min, tzinfo=timezone.utc)

    def _utc_end(day: date):
        return datetime.combine(day + datetime.timedelta(days=1), time.min, tzinfo=timezone.utc)

    start_dt = _utc_start(start_date)
    end_dt = _utc_end(end_date)

    # Загрузить заказы с компонентами (та же логика, что и в ReportRepository._load_orders)
    from sqlalchemy import or_
    query = (
        select(OrderModel)
        .options(
            selectinload(OrderModel.components).selectinload(OrderComponentsModel.component),
            selectinload(OrderModel.client),
            selectinload(OrderModel.manager),
            selectinload(OrderModel.master),
            selectinload(OrderModel.device),
        )
        .where(
            or_(
                (OrderModel.created_at >= start_dt) & (OrderModel.created_at < end_dt),
                (OrderModel.completed_at != None) & (OrderModel.completed_at >= start_dt) & (OrderModel.completed_at < end_dt),
            )
        )
        .order_by(OrderModel.created_at.asc())
    )
    result = await session.execute(query)
    orders = result.scalars().all()

    # Вычислить выручку
    completed_orders = [o for o in orders if normalize_order_status(o.status) == OrderStatus.COMPLETED.value]
    
    orders_detail = []
    total_revenue = 0.0
    
    for order in orders:
        # Используем total_price из заказа
        order_revenue = float(order.total_price or 0)
        
        if order in completed_orders:
            total_revenue += order_revenue
        
        orders_detail.append({
            "order_id": order.id,
            "title": order.title,
            "status": order.status,
            "normalized_status": normalize_order_status(order.status),
            "is_completed": order in completed_orders,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "completed_at": order.completed_at.isoformat() if order.completed_at else None,
            "order_revenue": order_revenue,
        })

    return {
        "period": f"{start_date.isoformat()} — {end_date.isoformat()}",
        "utc_start": start_dt.isoformat(),
        "utc_end": end_dt.isoformat(),
        "total_orders": len(orders),
        "completed_orders": len(completed_orders),
        "total_revenue": total_revenue,
        "orders": orders_detail,
    }
