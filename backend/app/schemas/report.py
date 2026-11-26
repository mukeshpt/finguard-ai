from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ReportSection(BaseModel):
    section_number: int
    title: str
    summary: str
    details: Any
    fact_vs_ai_label: str  # "Factual Record", "Deterministic Math", "Retrieved Evidence", "AI / Analytical Assessment", "Advisory Notice"


class InvestigationReportOut(BaseModel):
    id: str
    investigation_id: str
    title: str
    overall_verdict: str
    confidence_score: float
    confidence_label: str
    analysis_mode: str
    is_saved: bool
    is_demo: bool
    is_shared: bool
    share_token: Optional[str] = None
    sections: List[ReportSection]
    markdown_content: str
    disclaimer: str
    created_at: datetime


class ReportExportRequest(BaseModel):
    format: str = "pdf"  # pdf | markdown | json


class ShareToggleRequest(BaseModel):
    is_shared: bool
