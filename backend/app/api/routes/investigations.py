from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, rate_limit_guard
from app.core.config import get_settings
from app.db.models import Claim, Evidence, Investigation, Report, User
from app.db.session import get_db
from app.schemas.investigation import (
    AnalyzeRequest,
    ClaimOut,
    CredibilityBreakdownOut,
    EvidenceOut,
    ExtractedEntitiesOut,
    InvestigationDetailOut,
    InvestigationSummaryOut,
)
from app.services.ai.factory import get_ai_provider
from app.services.analysis.claim_extractor import (
    classify_claim_domain,
    extract_financial_entities,
    split_into_claims,
)
from app.services.analysis.investigator import run_investigation
from app.services.analysis.manipulation_detector import detect_financial_manipulation
from app.services.analysis.math_verifier import run_deterministic_math_checks
from app.services.analysis.rag_pipeline import retrieve_evidence_for_claim
from app.services.analysis.span_builder import build_claim_spans
from app.services.ingestion.ocr_service import extract_text_from_image
from app.services.ingestion.pdf_extractor import extract_text_from_document
from app.services.ingestion.sanitizer import validate_upload_magic_bytes
from app.services.ingestion.text_processor import process_text_input
from app.services.ingestion.url_extractor import extract_url_content, extract_video_transcript
from app.services.reports.report_builder import DISCLAIMER_TEXT


router = APIRouter(prefix="/investigations", tags=["Investigations"])


def _serialize_evidence(ev: Evidence) -> EvidenceOut:
    bd = ev.credibility_breakdown_json or {}
    return EvidenceOut(
        id=ev.id,
        claim_id=ev.claim_id,
        source_title=ev.source_title,
        source_url=ev.source_url,
        publisher=ev.publisher,
        publication_date=ev.publication_date,
        evidence_type=ev.evidence_type,
        stance_summary=ev.stance_summary,
        extracted_snippet=ev.extracted_snippet,
        relevance=ev.relevance,
        credibility_score=ev.credibility_score,
        credibility_tier=ev.credibility_tier,
        is_primary_source=ev.is_primary_source,
        is_outdated=ev.is_outdated,
        credibility_breakdown=CredibilityBreakdownOut(
            authority=float(bd.get("authority", 70)),
            transparency=float(bd.get("transparency", 70)),
            freshness=float(bd.get("freshness", 70)),
            primary_vs_secondary=float(bd.get("primary_vs_secondary", 70)),
            domain_expertise=float(bd.get("domain_expertise", 70)),
            evidence_quality=float(bd.get("evidence_quality", 70)),
        ),
    )


def _serialize_detail(inv: Investigation) -> InvestigationDetailOut:
    claims_out: List[ClaimOut] = []
    for cl in inv.claims:
        ent = cl.entities_json or {}
        claims_out.append(
            ClaimOut(
                id=cl.id,
                order_index=cl.order_index,
                claim_text=cl.claim_text,
                category=cl.category,
                verdict=cl.verdict,
                confidence_score=cl.confidence_score,
                explanation=cl.explanation,
                what_is_accurate=cl.what_is_accurate,
                what_is_inaccurate=cl.what_is_inaccurate,
                missing_context=cl.missing_context,
                entities=ExtractedEntitiesOut(
                    numbers=ent.get("numbers", []),
                    percentages=ent.get("percentages", []),
                    currencies=ent.get("currencies", []),
                    dates=ent.get("dates", []),
                    organizations=ent.get("organizations", []),
                ),
                spans=cl.spans_json or [],
                math_checks=cl.math_checks_json or [],
                manipulation_flags=cl.manipulation_flags_json or [],
                evidence=[_serialize_evidence(ev) for ev in cl.evidence_items],
            )
        )
    summary_json = inv.summary_json or {}
    return InvestigationDetailOut(
        id=inv.id,
        user_id=inv.user_id,
        title=inv.title,
        input_type=inv.input_type,
        original_content=inv.original_content,
        extracted_text=inv.extracted_text,
        source_url=inv.source_url,
        source_filename=inv.source_filename,
        status=inv.status,
        overall_verdict=inv.overall_verdict,
        confidence_score=inv.confidence_score,
        confidence_label=inv.confidence_label,
        analysis_mode=inv.analysis_mode,
        is_demo=inv.is_demo,
        is_saved=inv.is_saved,
        is_shared=inv.is_shared,
        share_token=inv.share_token,
        limitations=summary_json.get("limitations", []),
        disclaimer=summary_json.get("disclaimer", DISCLAIMER_TEXT),
        extraction_metadata=summary_json.get("extraction_metadata", {}),
        claims=claims_out,
        report_id=inv.report.id if inv.report else None,
        created_at=inv.created_at,
    )


def _serialize_summary(inv: Investigation) -> InvestigationSummaryOut:
    primary_cat = inv.claims[0].category if inv.claims else "Personal Finance"
    return InvestigationSummaryOut(
        id=inv.id,
        title=inv.title,
        input_type=inv.input_type,
        overall_verdict=inv.overall_verdict,
        confidence_score=inv.confidence_score,
        confidence_label=inv.confidence_label,
        analysis_mode=inv.analysis_mode,
        is_demo=inv.is_demo,
        is_saved=inv.is_saved,
        claim_count=len(inv.claims),
        primary_category=primary_cat,
        created_at=inv.created_at,
    )


@router.post("/analyze", response_model=InvestigationDetailOut, status_code=status.HTTP_201_CREATED)
def analyze_claim(
    payload: AnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    try:
        source_url = None
        if payload.input_type == "text":
            extracted_text, meta = process_text_input(payload.content)
        elif payload.input_type == "url":
            source_url = payload.content.strip()
            extracted_text, meta = extract_url_content(source_url)
        elif payload.input_type == "video":
            source_url = payload.content.strip()
            extracted_text, meta = extract_video_transcript(source_url)
        else:
            raise ValueError("Unsupported input type for JSON analysis.")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    inv = run_investigation(
        db=db,
        user=current_user,
        input_type=payload.input_type,
        original_content=payload.content,
        extracted_text=extracted_text,
        extraction_metadata=meta,
        title=payload.title,
        source_url=source_url,
        ai_provider_override=payload.ai_provider_override,
    )
    return _serialize_detail(inv)


@router.post("/analyze-upload", response_model=InvestigationDetailOut, status_code=status.HTTP_201_CREATED)
async def analyze_file_upload(
    input_type: str = Form(...),
    title: Optional[str] = Form(default=None),
    ai_provider_override: Optional[str] = Form(default=None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    settings = get_settings()
    if input_type not in {"image", "pdf", "document"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid upload input_type.")

    content_bytes = await file.read()
    filename = file.filename or "upload"

    try:
        validate_upload_magic_bytes(filename, content_bytes, input_type, settings.max_upload_bytes)
        if input_type == "image":
            extracted_text, meta = extract_text_from_image(content_bytes, filename)
            resolved_type = "image"
        else:
            extracted_text, meta = extract_text_from_document(content_bytes, filename)
            resolved_type = "pdf" if filename.lower().endswith(".pdf") else "document"
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    inv = run_investigation(
        db=db,
        user=current_user,
        input_type=resolved_type,
        original_content=f"[Uploaded {resolved_type}: {filename}]\n\n{extracted_text}",
        extracted_text=extracted_text,
        extraction_metadata=meta,
        title=title,
        source_filename=filename,
        ai_provider_override=ai_provider_override,
    )
    return _serialize_detail(inv)


@router.post("/preview-analyze")
def preview_analyze_public(
    payload: AnalyzeRequest,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    """
    Lightweight non-persisted interactive preview for the Landing Page product demo.
    Only accepts text input; full multimodal persistence requires authentication.
    """
    if payload.input_type != "text":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Public preview supports text claims only.")
    try:
        extracted_text, meta = process_text_input(payload.content[:1500])
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    provider, provider_notice = get_ai_provider("auto")
    claims = split_into_claims(extracted_text, max_claims=2)
    claim_results = []
    limitations = [provider_notice] if provider_notice else []

    for c_text in claims:
        category = classify_claim_domain(c_text)
        math_checks = run_deterministic_math_checks(c_text)
        flags = detect_financial_manipulation(c_text, math_checks, meta)
        evidence, rag_limits = retrieve_evidence_for_claim(db, c_text, category, top_k=3)
        limitations.extend(rag_limits)
        try:
            ai_res = provider.analyze_claim(c_text, category, evidence, math_checks, flags)
        except Exception:
            from app.services.ai.heuristic_engine import HeuristicRAGProvider
            ai_res = HeuristicRAGProvider().analyze_claim(c_text, category, evidence, math_checks, flags)
        spans = build_claim_spans(
            c_text,
            str(ai_res.get("verdict", "Insufficient Evidence")),
            evidence,
            math_checks,
            flags,
            ai_res.get("span_overrides"),
        )
        claim_results.append({
            "claim_text": c_text,
            "category": category,
            "verdict": ai_res.get("verdict", "Insufficient Evidence"),
            "confidence_score": ai_res.get("confidence_score", 55.0),
            "explanation": ai_res.get("explanation", ""),
            "what_is_accurate": ai_res.get("what_is_accurate"),
            "what_is_inaccurate": ai_res.get("what_is_inaccurate"),
            "spans": spans,
            "math_checks": math_checks,
            "manipulation_flags": flags,
            "evidence": evidence,
        })

    return {
        "analysis_mode": provider.provider_name,
        "limitations": list(dict.fromkeys(limitations)),
        "disclaimer": DISCLAIMER_TEXT,
        "claims": claim_results,
    }


@router.get("/demos", response_model=List[InvestigationSummaryOut])
def list_demo_investigations(db: Session = Depends(get_db)):
    """Publicly list clearly marked demonstration investigations."""
    demos = (
        db.query(Investigation)
        .filter(Investigation.is_demo == True)
        .order_by(Investigation.created_at.desc())
        .all()
    )
    return [_serialize_summary(d) for d in demos]


@router.get("", response_model=List[InvestigationSummaryOut])
def list_user_investigations(
    verdict: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    saved_only: bool = Query(default=False),
    search: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Investigation).filter(Investigation.user_id == current_user.id)
    if verdict and verdict != "All":
        query = query.filter(Investigation.overall_verdict == verdict)
    if saved_only:
        query = query.filter(Investigation.is_saved == True)
    if search:
        like_pat = f"%{search.strip()}%"
        query = query.filter(
            (Investigation.title.ilike(like_pat)) | (Investigation.original_content.ilike(like_pat))
        )

    rows = query.order_by(Investigation.created_at.desc()).all()
    if category and category != "All":
        rows = [r for r in rows if any(c.category == category for c in r.claims)]
    return [_serialize_summary(r) for r in rows]


@router.get("/{investigation_id}", response_model=InvestigationDetailOut)
def get_investigation(
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigation not found.")
    if inv.user_id != current_user.id and not inv.is_demo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to private investigation.")
    return _serialize_detail(inv)


@router.get("/{investigation_id}/evidence", response_model=List[EvidenceOut])
def get_investigation_evidence(
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigation not found.")
    if inv.user_id != current_user.id and not inv.is_demo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return [_serialize_evidence(ev) for ev in inv.evidence_items]


@router.post("/{investigation_id}/save")
def toggle_save_investigation(
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigation not found.")
    if inv.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot modify another user's investigation.")

    inv.is_saved = not inv.is_saved
    if inv.report:
        inv.report.is_saved = inv.is_saved
    db.commit()
    return {"id": inv.id, "is_saved": inv.is_saved}


@router.delete("/{investigation_id}", status_code=status.HTTP_200_OK)
def delete_investigation(
    investigation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
    if not inv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Investigation not found.")
    if inv.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot delete another user's investigation.")

    db.delete(inv)
    db.commit()
    return {"deleted": True, "id": investigation_id}
