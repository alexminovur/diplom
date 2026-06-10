from __future__ import annotations

import asyncio
import csv
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Iterable
from uuid import uuid4

from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.order_components import OrderComponentsModel
from src.models.order_metrics import OrderMetricsModel
from src.models.orders import OrderModel, OrderStatus, normalize_order_status
from src.models.reports import ReportModel
from src.models.users import UserModel
from src.schemas.reports import SReportGenerate, SReportRead


REPORTS_DIR = Path(__file__).resolve().parents[2] / "storage" / "reports"
ALLOWED_MANAGER_REPORTS = {"finance", "orders", "clients"}


def _utc_start(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=timezone.utc)


def _utc_end(day: date) -> datetime:
    return datetime.combine(day + timedelta(days=1), time.min, tzinfo=timezone.utc)


def _safe_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value)


def _money(value: float | int | None) -> str:
    if value is None:
        return "0.00"
    return f"{float(value):.2f}"


def _seconds_to_human(seconds: float | int | None) -> str:
    if not seconds:
        return "0 сек."
    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    parts: list[str] = []
    if hours:
        parts.append(f"{hours} ч")
    if minutes:
        parts.append(f"{minutes} мин")
    if secs or not parts:
        parts.append(f"{secs} сек")
    return " ".join(parts)


def _to_float(value: Any) -> float:
    try:
        return float(value)
    except Exception:
        return 0.0


@dataclass
class ReportSummaryItem:
    label: str
    value: str


@dataclass
class ReportTable:
    title: str
    headers: list[str]
    rows: list[list[Any]] = field(default_factory=list)


@dataclass
class ReportDocument:
    title: str
    period: str
    summary: list[ReportSummaryItem] = field(default_factory=list)
    tables: list[ReportTable] = field(default_factory=list)
    include_charts: bool = False


@dataclass
class GeneratedReportFile:
    record: ReportModel
    path: Path


class ReportRepository:
    @classmethod
    async def build_document(
        cls,
        session: AsyncSession,
        report_type: str,
        start_date: date,
        end_date: date,
        include_statistics: bool,
        include_charts: bool,
    ) -> ReportDocument:
        start_dt = _utc_start(start_date)
        end_dt = _utc_end(end_date)

        if report_type == "finance":
            return await cls._build_finance_document(session, start_date, end_date, start_dt, end_dt, include_statistics, include_charts)
        if report_type == "orders":
            return await cls._build_orders_document(session, start_date, end_date, start_dt, end_dt, include_statistics, include_charts)
        if report_type == "clients":
            return await cls._build_clients_document(session, start_date, end_date, start_dt, end_dt, include_statistics, include_charts)
        if report_type == "employees":
            return await cls._build_employees_document(session, start_date, end_date, start_dt, end_dt, include_statistics, include_charts)
        raise ValueError("Unsupported report type")

    @classmethod
    async def generate_reports(
        cls,
        session: AsyncSession,
        created_by: int | None,
        request: SReportGenerate,
    ) -> list[GeneratedReportFile]:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        base_stamp = uuid4().hex[:12]
        document = await cls.build_document(
            session=session,
            report_type=request.report_type,
            start_date=request.start_date,
            end_date=request.end_date,
            include_statistics=request.include_statistics,
            include_charts=request.include_charts,
        )

        generated: list[GeneratedReportFile] = []
        try:
            for report_format in request.formats:
                file_path = cls._build_file_path(
                    report_type=request.report_type,
                    start_date=request.start_date,
                    end_date=request.end_date,
                    report_format=report_format,
                    stamp=base_stamp,
                )
                await asyncio.to_thread(cls._write_document, document, report_format, file_path)

                record = ReportModel(
                    created_by=created_by,
                    report_type=request.report_type,
                    start_date=request.start_date,
                    end_date=request.end_date,
                    file_format=report_format,
                    file_path=str(file_path),
                    file_size=file_path.stat().st_size,
                )
                session.add(record)
                generated.append(GeneratedReportFile(record=record, path=file_path))

            await session.commit()
            for item in generated:
                await session.refresh(item.record)
            return generated
        except Exception:
            await session.rollback()
            for item in generated:
                item.path.unlink(missing_ok=True)
            raise

    @classmethod
    async def list_reports(cls, session: AsyncSession, current_user: UserModel) -> list[ReportModel]:
        query = select(ReportModel).order_by(ReportModel.created_at.desc())
        if current_user.role == "manager":
            query = query.where(ReportModel.created_by == current_user.id)
        elif current_user.role != "admin":
            return []
        result = await session.execute(query)
        return result.scalars().all()

    @classmethod
    async def get_report(cls, session: AsyncSession, report_id: int) -> ReportModel | None:
        result = await session.execute(select(ReportModel).where(ReportModel.id == report_id))
        return result.scalars().first()

    @classmethod
    async def delete_report(cls, session: AsyncSession, report: ReportModel) -> None:
        path = Path(report.file_path)
        if path.exists():
            path.unlink(missing_ok=True)
        await session.delete(report)
        await session.commit()

    @classmethod
    def to_schema(cls, report: ReportModel, download_url: str | None = None) -> SReportRead:
        return SReportRead(
            id=report.id,
            created_at=report.created_at,
            created_by=report.created_by,
            report_type=report.report_type,  # type: ignore[arg-type]
            start_date=report.start_date,
            end_date=report.end_date,
            format=report.file_format,  # type: ignore[arg-type]
            file_path=report.file_path,
            file_size=report.file_size,
            download_url=download_url,
        )

    @classmethod
    def _build_file_path(cls, report_type: str, start_date: date, end_date: date, report_format: str, stamp: str) -> Path:
        folder = REPORTS_DIR / report_type
        folder.mkdir(parents=True, exist_ok=True)
        filename = f"report_{report_type}_{start_date.isoformat()}_{end_date.isoformat()}_{stamp}.{report_format}"
        return folder / filename

    @classmethod
    def _write_document(cls, document: ReportDocument, report_format: str, file_path: Path) -> None:
        if report_format == "csv":
            cls._write_csv(document, file_path)
        elif report_format == "xlsx":
            cls._write_xlsx(document, file_path)
        elif report_format == "pdf":
            cls._write_pdf(document, file_path)
        else:
            raise ValueError("Unsupported format")

    @staticmethod
    def _write_csv(document: ReportDocument, file_path: Path) -> None:
        with file_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([document.title])
            writer.writerow(["Период", document.period])
            writer.writerow([])
            if document.summary:
                writer.writerow(["Показатель", "Значение"])
                for item in document.summary:
                    writer.writerow([item.label, item.value])
                writer.writerow([])
            for table in document.tables:
                writer.writerow([table.title])
                writer.writerow(table.headers)
                for row in table.rows:
                    writer.writerow([_safe_str(value) for value in row])
                writer.writerow([])

    @classmethod
    def _write_xlsx(cls, document: ReportDocument, file_path: Path) -> None:
        workbook = Workbook()
        default_sheet = workbook.active
        default_sheet.title = "Summary"
        default_sheet.append(["Показатель", "Значение"])
        for item in document.summary:
            default_sheet.append([item.label, item.value])

        for table in document.tables:
            sheet = workbook.create_sheet(title=cls._sanitize_sheet_name(table.title))
            sheet.append(table.headers)
            for row in table.rows:
                sheet.append([_safe_str(value) for value in row])

        if document.include_charts and document.tables:
            chart_sheet = workbook.create_sheet(title="Charts")
            chart_sheet.append([document.tables[0].title, "Значение"])
            for row in document.tables[0].rows[:10]:
                label = _safe_str(row[0]) if row else ""
                value = _to_float(row[1] if len(row) > 1 else 0)
                chart_sheet.append([label, value])

        workbook.save(file_path)

    @classmethod
    def _write_pdf(cls, document: ReportDocument, file_path: Path) -> None:
        font_name = cls._register_unicode_font()
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontName=font_name,
            fontSize=16,
            leading=20,
            spaceAfter=8,
        )
        normal_style = ParagraphStyle(
            "ReportNormal",
            parent=styles["BodyText"],
            fontName=font_name,
            fontSize=10,
            leading=14,
        )

        doc = SimpleDocTemplate(
            str(file_path),
            pagesize=A4,
            leftMargin=15 * mm,
            rightMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm,
        )

        story: list[Any] = []
        story.append(Paragraph(document.title, title_style))
        story.append(Paragraph(f"Период: {document.period}", normal_style))
        story.append(Spacer(1, 6 * mm))

        if document.summary:
            story.append(Paragraph("Сводная статистика", normal_style))
            summary_data = [["Показатель", "Значение"]] + [[item.label, item.value] for item in document.summary]
            story.append(cls._pdf_table(summary_data, font_name))
            story.append(Spacer(1, 4 * mm))

        for table in document.tables:
            story.append(Paragraph(table.title, normal_style))
            table_data = [table.headers] + [[_safe_str(value) for value in row] for row in table.rows]
            story.append(cls._pdf_table(table_data, font_name))
            story.append(Spacer(1, 4 * mm))

        if document.include_charts and document.tables:
            chart_rows = [[document.tables[0].title, "Значение"]]
            for row in document.tables[0].rows[:10]:
                label = _safe_str(row[0]) if row else ""
                value = _to_float(row[1] if len(row) > 1 else 0)
                chart_rows.append([label, f"{value:.2f}"])
            story.append(Paragraph("Графики (данные для MVP)", normal_style))
            story.append(cls._pdf_table(chart_rows, font_name))

        doc.build(story)

    @classmethod
    def _pdf_table(cls, data: list[list[Any]], font_name: str) -> Table:
        table = Table([[Paragraph(_safe_str(cell), ParagraphStyle("cell", fontName=font_name, fontSize=9, leading=11)) for cell in row] for row in data], repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), font_name),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef7")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        return table

    @classmethod
    def _register_unicode_font(cls) -> str:
        font_candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
            "/Library/Fonts/Arial Unicode.ttf",
        ]
        for index, path in enumerate(font_candidates, start=1):
            font_path = Path(path)
            if font_path.exists():
                font_name = f"DiplomUnicode{index}"
                if font_name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(font_name, str(font_path)))
                return font_name
        return "Helvetica"

    @staticmethod
    def _sanitize_sheet_name(name: str) -> str:
        cleaned = "".join(ch for ch in name if ch not in "/\\?*[]:")
        return cleaned[:31] or "Sheet"

    @classmethod
    def _build_chart_rows(cls, table: ReportTable) -> list[list[Any]]:
        rows: list[list[Any]] = [[table.title, "Значение"]]
        for row in table.rows[:10]:
            label = _safe_str(row[0]) if row else ""
            value = _to_float(row[1] if len(row) > 1 else 0)
            rows.append([label, f"{value:.2f}"])
        return rows

    @classmethod
    async def _load_orders(cls, session: AsyncSession, start_dt: datetime, end_dt: datetime) -> list[OrderModel]:
        # Load orders that were either created in the requested period OR completed in the period.
        # Previously we filtered only by created_at which caused completed orders (created earlier)
        # to be missed when generating financial reports by completion date.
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
                    # created in period
                    (OrderModel.created_at >= start_dt) & (OrderModel.created_at < end_dt),
                    # or completed in period (completed_at may be null)
                    (OrderModel.completed_at != None) & (OrderModel.completed_at >= start_dt) & (OrderModel.completed_at < end_dt),
                )
            )
            .order_by(OrderModel.created_at.asc())
        )
        result = await session.execute(query)
        return result.scalars().all()

    @classmethod
    async def _load_metrics_map(cls, session: AsyncSession, order_ids: Iterable[int]) -> dict[int, OrderMetricsModel]:
        ids = list(order_ids)
        if not ids:
            return {}
        result = await session.execute(select(OrderMetricsModel).where(OrderMetricsModel.order_id.in_(ids)))
        metrics = result.scalars().all()
        return {item.order_id: item for item in metrics}

    @classmethod
    async def _build_finance_document(cls, session: AsyncSession, start_date: date, end_date: date, start_dt: datetime, end_dt: datetime, include_statistics: bool, include_charts: bool) -> ReportDocument:
        orders = await cls._load_orders(session, start_dt, end_dt)
        completed_orders = [order for order in orders if normalize_order_status(order.status) == OrderStatus.COMPLETED.value]

        revenue_by_day: dict[str, float] = defaultdict(float)
        revenue_by_service: dict[str, float] = defaultdict(float)
        total_revenue = 0.0
        for order in completed_orders:
            # Используем total_price из заказа
            order_revenue = float(order.total_price or 0)
            total_revenue += order_revenue
            day_key = (order.completed_at or order.created_at).date().isoformat()
            revenue_by_day[day_key] += order_revenue
            service_key = order.title or (order.device.name if order.device else "Без названия")
            revenue_by_service[service_key] += order_revenue

        summary: list[ReportSummaryItem] = []
        if include_statistics:
            summary = [
                ReportSummaryItem(label="Общая выручка", value=_money(total_revenue)),
                ReportSummaryItem(label="Средний чек", value=_money(total_revenue / len(completed_orders) if completed_orders else 0)),
                ReportSummaryItem(label="Количество оплаченных заказов", value=str(len(completed_orders))),
                ReportSummaryItem(label="Количество неоплаченных заказов", value=str(len(orders) - len(completed_orders))),
            ]

        tables = [
            ReportTable(
                title="Выручка по дням",
                headers=["Дата", "Выручка"],
                rows=[[day, _money(amount)] for day, amount in sorted(revenue_by_day.items())],
            ),
            ReportTable(
                title="Выручка по заказам",
                headers=["Заказ", "Выручка"],
                rows=[[name, _money(amount)] for name, amount in sorted(revenue_by_service.items(), key=lambda item: item[1], reverse=True)],
            ),
        ]
        return ReportDocument(title="Финансовый отчет", period=f"{start_date.isoformat()} — {end_date.isoformat()}", summary=summary, tables=tables, include_charts=include_charts)

    @classmethod
    async def _build_orders_document(cls, session: AsyncSession, start_date: date, end_date: date, start_dt: datetime, end_dt: datetime, include_statistics: bool, include_charts: bool) -> ReportDocument:
        orders = await cls._load_orders(session, start_dt, end_dt)
        metrics_map = await cls._load_metrics_map(session, (order.id for order in orders))

        status_counts: dict[str, int] = defaultdict(int)
        completed_durations: list[int] = []
        for order in orders:
            normalized = normalize_order_status(order.status) or order.status
            status_counts[normalized] += 1
            if normalized == OrderStatus.COMPLETED.value:
                metrics = metrics_map.get(order.id)
                if metrics and metrics.time_to_complete is not None:
                    completed_durations.append(int(metrics.time_to_complete))
                elif order.completed_at:
                    completed_durations.append(int((order.completed_at - order.created_at).total_seconds()))

        summary: list[ReportSummaryItem] = []
        if include_statistics:
            summary = [
                ReportSummaryItem(label="Количество созданных заказов", value=str(len(orders))),
                ReportSummaryItem(label="Количество завершенных заказов", value=str(status_counts.get(OrderStatus.COMPLETED.value, 0))),
                ReportSummaryItem(label="Количество отмененных заказов", value=str(status_counts.get(OrderStatus.CANCELLED.value, 0))),
                ReportSummaryItem(label="Среднее время выполнения", value=_seconds_to_human(sum(completed_durations) / len(completed_durations) if completed_durations else 0)),
            ]

        tables = [
            ReportTable(
                title="Распределение по статусам",
                headers=["Статус", "Количество"],
                rows=[[status, count] for status, count in sorted(status_counts.items(), key=lambda item: item[1], reverse=True)],
            )
        ]
        return ReportDocument(title="Отчет по заказам", period=f"{start_date.isoformat()} — {end_date.isoformat()}", summary=summary, tables=tables, include_charts=include_charts)

    @classmethod
    async def _build_clients_document(cls, session: AsyncSession, start_date: date, end_date: date, start_dt: datetime, end_dt: datetime, include_statistics: bool, include_charts: bool) -> ReportDocument:
        orders = await cls._load_orders(session, start_dt, end_dt)
        client_ids = {order.client_id for order in orders if order.client_id is not None}
        clients_result = await session.execute(
            select(UserModel).where(UserModel.role == "client", UserModel.created_at >= start_dt, UserModel.created_at < end_dt)
        )
        new_clients = clients_result.scalars().all()

        order_counts: dict[int, int] = defaultdict(int)
        for order in orders:
            if order.client_id is not None:
                order_counts[order.client_id] += 1

        repeat_clients = sum(1 for count in order_counts.values() if count > 1)
        summary: list[ReportSummaryItem] = []
        if include_statistics:
            summary = [
                ReportSummaryItem(label="Новые клиенты", value=str(len(new_clients))),
                ReportSummaryItem(label="Повторные клиенты", value=str(repeat_clients)),
                ReportSummaryItem(label="Количество клиентов с заказами", value=str(len(client_ids))),
            ]

        rows: list[list[Any]] = []
        if order_counts:
            users_result = await session.execute(select(UserModel).where(UserModel.id.in_(order_counts.keys())))
            users = {user.id: user for user in users_result.scalars().all()}
            for client_id, count in sorted(order_counts.items(), key=lambda item: item[1], reverse=True):
                user = users.get(client_id)
                rows.append([
                    user.name if user else f"Клиент #{client_id}",
                    user.email if user else "",
                    count,
                ])

        tables = [
            ReportTable(
                title="Количество заказов на клиента",
                headers=["Клиент", "Email", "Заказов"],
                rows=rows,
            )
        ]
        return ReportDocument(title="Отчет по клиентам", period=f"{start_date.isoformat()} — {end_date.isoformat()}", summary=summary, tables=tables, include_charts=include_charts)

    @classmethod
    async def _build_employees_document(cls, session: AsyncSession, start_date: date, end_date: date, start_dt: datetime, end_dt: datetime, include_statistics: bool, include_charts: bool) -> ReportDocument:
        orders = await cls._load_orders(session, start_dt, end_dt)
        metrics_map = await cls._load_metrics_map(session, (order.id for order in orders))
        masters_result = await session.execute(select(UserModel).where(UserModel.role == "master"))
        masters = masters_result.scalars().all()

        stats: dict[int, dict[str, Any]] = {
            master.id: {"processed": 0, "closed": 0, "durations": []}
            for master in masters
        }
        for order in orders:
            if order.master_id is None:
                continue
            stats.setdefault(order.master_id, {"processed": 0, "closed": 0, "durations": []})
            stats[order.master_id]["processed"] += 1
            normalized = normalize_order_status(order.status) or order.status
            if normalized == OrderStatus.COMPLETED.value:
                stats[order.master_id]["closed"] += 1
                metrics = metrics_map.get(order.id)
                if metrics and metrics.time_to_complete is not None:
                    stats[order.master_id]["durations"].append(int(metrics.time_to_complete))
                elif order.completed_at:
                    stats[order.master_id]["durations"].append(int((order.completed_at - order.created_at).total_seconds()))

        rows: list[list[Any]] = []
        total_processed = 0
        total_closed = 0
        all_durations: list[int] = []
        for master in masters:
            master_stats = stats.get(master.id, {"processed": 0, "closed": 0, "durations": []})
            durations = master_stats["durations"]
            avg_duration = sum(durations) / len(durations) if durations else 0
            rating = round((master_stats["closed"] / max(avg_duration / 3600, 0.25)), 2) if master_stats["closed"] else 0.0
            total_processed += int(master_stats["processed"])
            total_closed += int(master_stats["closed"])
            all_durations.extend(durations)
            rows.append([
                master.name,
                master.email or "",
                master_stats["processed"],
                master_stats["closed"],
                _seconds_to_human(avg_duration),
                rating,
            ])

        summary: list[ReportSummaryItem] = []
        if include_statistics:
            summary = [
                ReportSummaryItem(label="Количество обработанных заказов", value=str(total_processed)),
                ReportSummaryItem(label="Количество закрытых заказов", value=str(total_closed)),
                ReportSummaryItem(label="Среднее время обработки", value=_seconds_to_human(sum(all_durations) / len(all_durations) if all_durations else 0)),
            ]

        tables = [
            ReportTable(
                title="Рейтинг сотрудников",
                headers=["Сотрудник", "Email", "Обработано", "Закрыто", "Среднее время", "Рейтинг"],
                rows=sorted(rows, key=lambda item: (item[5], item[3]), reverse=True),
            )
        ]
        return ReportDocument(title="Отчет по сотрудникам", period=f"{start_date.isoformat()} — {end_date.isoformat()}", summary=summary, tables=tables, include_charts=include_charts)

