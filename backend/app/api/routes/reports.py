import json
import secrets
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Investigation, Report, User
from app.db.session import get_db
from app.schemas.report import InvestigationReportOut, ReportExportRequest, ShareToggleRequest
from app.services.reports.pdf_exporter import generate_report_pdf
from app.services.reports.report_builder import DISCLAIMER_TEXT


router = APIRouter(prefix="/reports", tags=["Reports"])


def _serialize_report(rep: Report) -> InvestigationReportOut:
    inv = rep.investigation
    content = rep.report_content or {}
    return InvestigationReportOut(
        id=rep.id,
        investigation_id=rep.investigation_id,
        title=inv.title,
        overall_verdict=inv.overall_verdict,
        confidence_score=inv.confidence_score,
        confidence_label=inv.confidence_label,
        analysis_mode=inv.analysis_mode,
        is_saved=rep.is_saved or inv.is_saved,
        is_demo=inv.is_demo,
        is_shared=inv.is_shared,
        share_token=inv.share_token,
        sections=content.get("sections", []),
        markdown_content=rep.markdown_content,
        disclaimer=content.get("disclaimer", DISCLAIMER_TEXT),
        created_at=rep.created_at,
    )


def _find_authorized_report(report_or_inv_id: str, user: User, db: Session) -> Report:
    rep = (
        db.query(Report)
        .filter((Report.id == report_or_inv_id) | (Report.investigation_id == report_or_inv_id))
        .first()
    )
    if not rep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if rep.user_id != user.id and not rep.investigation.is_demo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to private report.")
    return rep


@router.get("", response_model=List[InvestigationReportOut])
def list_user_reports(
    saved_only: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Report).filter(Report.user_id == current_user.id)
    if saved_only:
        query = query.filter(Report.is_saved == True)
    rows = query.order_by(Report.created_at.desc()).all()
    return [_serialize_report(r) for r in rows]


@router.get("/shared/{share_token}", response_model=InvestigationReportOut)
def get_shared_report(share_token: str, db: Session = Depends(get_db)):
    inv = (
        db.query(Investigation)
        .filter(Investigation.share_token == share_token, Investigation.is_shared == True)
        .first()
    )
    if not inv or not inv.report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shared report not found or sharing disabled.")
    return _serialize_report(inv.report)


@router.get("/{report_id}", response_model=InvestigationReportOut)
def get_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rep = _find_authorized_report(report_id, current_user, db)
    return _serialize_report(rep)


@router.post("/{report_id}/share")
def toggle_share_report(
    report_id: str,
    payload: ShareToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rep = _find_authorized_report(report_id, current_user, db)
    if rep.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the owner can change sharing settings.")
    inv = rep.investigation
    inv.is_shared = payload.is_shared
    if payload.is_shared and not inv.share_token:
        inv.share_token = secrets.token_urlsafe(16)
    elif not payload.is_shared:
        inv.share_token = None
    db.commit()
    return {"is_shared": inv.is_shared, "share_token": inv.share_token}


@router.post("/{report_id}/export")
def export_report(
    report_id: str,
    payload: ReportExportRequest = ReportExportRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rep = _find_authorized_report(report_id, current_user, db)
    inv = rep.investigation
    content = rep.report_content or {}
    fmt = payload.format.lower().strip()

    if fmt == "markdown":
        return Response(
            content=rep.markdown_content.encode("utf-8"),
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="finguard-report-{inv.id[:8]}.md"'},
        )
    if fmt == "json":
        serialized = _serialize_report(rep).model_dump(mode="json")
        return Response(
            content=json.dumps(serialized, indent=2).encode("utf-8"),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="finguard-report-{inv.id[:8]}.json"'},
        )

    pdf_bytes = generate_report_pdf(
        title=inv.title,
        verdict=inv.overall_verdict,
        confidence_score=inv.confidence_score,
        confidence_label=inv.confidence_label,
        analysis_mode=inv.analysis_mode,
        sections=content.get("sections", []),
        disclaimer=content.get("disclaimer", DISCLAIMER_TEXT),
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="finguard-report-{inv.id[:8]}.pdf"'},
    )
