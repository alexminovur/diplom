from __future__ import annotations

from datetime import date, datetime
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, Field
from pydantic.config import ConfigDict

ReportType = Literal["finance", "orders", "clients", "employees"]
ReportFormat = Literal["pdf", "xlsx", "csv"]


class SReportGenerate(BaseModel):
    report_type: ReportType
    start_date: date
    end_date: date
    formats: Annotated[list[ReportFormat], Field(min_length=1)] = Field(default_factory=lambda: ["pdf"])
    include_charts: bool = False
    include_statistics: bool = True


class SReportRead(BaseModel):
    id: int
    created_at: datetime
    created_by: Optional[int] = None
    report_type: ReportType
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    format: ReportFormat
    file_path: str
    file_size: int
    download_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class SReportSummaryItem(BaseModel):
    label: str
    value: str


class SReportTable(BaseModel):
    title: str
    headers: list[str]
    rows: list[list[str]]


class SReportDocument(BaseModel):
    title: str
    period: str
    summary: list[SReportSummaryItem] = Field(default_factory=list)
    tables: list[SReportTable] = Field(default_factory=list)
    include_charts: bool = False

