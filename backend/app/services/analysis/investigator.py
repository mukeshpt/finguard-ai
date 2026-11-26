import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.db.models import Claim, Evidence, Investigation, Report, User
from app.services.ai.factory import get_ai_provider
from app.services.ai.heuristic_engine import HeuristicRAGProvider
from app.services.analysis.claim_extractor import (
    classify_claim_domain,
    extract_financial_entities,
    split_into_claims,
)
from app.services.analysis.manipulation_detector import detect_financial_manipulation
from app.services.analysis.math_verifier import run_deterministic_math_checks
from app.services.analysis.rag_pipeline import retrieve_evidence_for_claim
from app.services.analysis.span_builder import build_claim_spans
from app.services.reports.report_builder import DISCLAIMER_TEXT, build_structured_report


VERDICT_SEVERITY_RANK = {
    "Factually False": 7,
    "Misleading": 6,
    "Outdated": 5,
    "Partially True": 4,
    "Unsupported": 3,
    "Insufficient Evidence": 2,
    "Satirical or Opinion-Based": 1,
    "Verified": 0,
}


def run_investigation(
    db: Session,
    user: User,
    input_type: str,
    original_content: str,
    extracted_text: str,
    extraction_metadata: Dict[str, Any],
    title: Optional[str] = None,
    source_url: Optional[str] = None,
    source_filename: Optional[str] = None,
    ai_provider_override: Optional[str] = None,
    is_demo: bool = False,
) -> Investigation:
    """
    Execute the complete FinGuard AI investigation pipeline and persist results to the database.
    """
    limitations: List[str] = []
    if extraction_metadata.get("sanitization_warnings"):
        limitations.extend(extraction_metadata["sanitization_warnings"])
    if extraction_metadata.get("visual_chart_warnings"):
        limitations.extend(extraction_metadata["visual_chart_warnings"])

    provider, provider_notice = get_ai_provider(ai_provider_override or user.preferred_ai_provider)
    if provider_notice:
        limitations.append(provider_notice)

    individual_claims = split_into_claims(extracted_text, max_claims=5)
    claims_payload: List[Dict[str, Any]] = []
    analysis_mode = provider.provider_name

    for idx, claim_text in enumerate(individual_claims):
        category = classify_claim_domain(claim_text)
        entities = extract_financial_entities(claim_text)
        math_checks = run_deterministic_math_checks(claim_text)
        manipulation_flags = detect_financial_manipulation(claim_text, math_checks, extraction_metadata)
        retrieved_evidence, rag_limits = retrieve_evidence_for_claim(db, claim_text, category, top_k=4)
        limitations.extend(rag_limits)

        # Call configured AI provider, falling back cleanly if external API errors occur
        try:
            ai_result = provider.analyze_claim(
                claim_text=claim_text,
                category=category,
                retrieved_evidence=retrieved_evidence,
                math_checks=math_checks,
                manipulation_flags=manipulation_flags,
            )
        except Exception as exc:
            limitations.append(
                f"External AI provider ({provider.provider_name}) encountered an error ({type(exc).__name__}); "
                "fell back to Deterministic Math + Local RAG Mode."
            )
            fallback = HeuristicRAGProvider()
            analysis_mode = fallback.provider_name
            ai_result = fallback.analyze_claim(
                claim_text=claim_text,
                category=category,
                retrieved_evidence=retrieved_evidence,
                math_checks=math_checks,
                manipulation_flags=manipulation_flags,
            )

        verdict = _normalize_verdict(ai_result.get("verdict"))
        confidence_score = float(min(98.0, max(15.0, float(ai_result.get("confidence_score", 60.0)))))
        spans = build_claim_spans(
            claim_text=claim_text,
            verdict=verdict,
            retrieved_evidence=retrieved_evidence,
            math_checks=math_checks,
            manipulation_flags=manipulation_flags,
            llm_span_overrides=ai_result.get("span_overrides"),
        )

        # If deterministic math or spans show both verified & inaccurate parts within one claim, reflect nuance
        statuses = {s["status"] for s in spans}
        if "verified" in statuses and ("inaccurate" in statuses or "misleading" in statuses) and verdict == "Verified":
            verdict = "Partially True"

        claims_payload.append({
            "order_index": idx,
            "claim_text": claim_text,
            "category": category,
            "verdict": verdict,
            "confidence_score": confidence_score,
            "explanation": str(ai_result.get("explanation") or ""),
            "what_is_accurate": ai_result.get("what_is_accurate"),
            "what_is_inaccurate": ai_result.get("what_is_inaccurate"),
            "missing_context": ai_result.get("missing_context"),
            "entities": entities,
            "spans": spans,
            "math_checks": math_checks,
            "manipulation_flags": manipulation_flags,
            "evidence": retrieved_evidence,
        })

    overall_verdict = _aggregate_overall_verdict(claims_payload)
    avg_confidence = round(
        sum(c["confidence_score"] for c in claims_payload) / max(1, len(claims_payload)),
        1,
    )
    confidence_label = _confidence_label(avg_confidence)
    dedup_limitations = list(dict.fromkeys(limitations))

    resolved_title = (title or "").strip() or _derive_title(extracted_text, extraction_metadata)

    inv = Investigation(
        id=str(uuid.uuid4()),
        user_id=user.id,
        title=resolved_title,
        input_type=input_type,
        original_content=original_content,
        extracted_text=extracted_text,
        source_url=source_url,
        source_filename=source_filename,
        status="completed",
        overall_verdict=overall_verdict,
        confidence_score=avg_confidence,
        confidence_label=confidence_label,
        analysis_mode=analysis_mode,
        is_demo=is_demo,
        is_saved=False,
        is_shared=False,
        summary_json={
            "limitations": dedup_limitations,
            "disclaimer": DISCLAIMER_TEXT,
            "extraction_metadata": extraction_metadata,
        },
    )
    db.add(inv)
    db.flush()

    for c_data in claims_payload:
        claim_id = str(uuid.uuid4())
        claim_row = Claim(
            id=claim_id,
            investigation_id=inv.id,
            order_index=c_data["order_index"],
            claim_text=c_data["claim_text"],
            category=c_data["category"],
            verdict=c_data["verdict"],
            confidence_score=c_data["confidence_score"],
            explanation=c_data["explanation"],
            what_is_accurate=c_data.get("what_is_accurate"),
            what_is_inaccurate=c_data.get("what_is_inaccurate"),
            missing_context=c_data.get("missing_context"),
            entities_json=c_data["entities"],
            spans_json=c_data["spans"],
            math_checks_json=c_data["math_checks"],
            manipulation_flags_json=c_data["manipulation_flags"],
        )
        db.add(claim_row)
        db.flush()

        for ev in c_data["evidence"]:
            ev_row = Evidence(
                id=ev["id"],
                claim_id=claim_id,
                investigation_id=inv.id,
                source_title=ev["source_title"],
                source_url=ev["source_url"],
                publisher=ev["publisher"],
                publication_date=ev["publication_date"],
                evidence_type=ev["evidence_type"],
                stance_summary=ev["stance_summary"],
                extracted_snippet=ev["extracted_snippet"],
                relevance=ev["relevance"],
                credibility_score=ev["credibility_score"],
                credibility_tier=ev["credibility_tier"],
                is_primary_source=ev["is_primary_source"],
                is_outdated=ev["is_outdated"],
                credibility_breakdown_json=ev["credibility_breakdown"],
            )
            db.add(ev_row)

    sections, md_content = build_structured_report(
        investigation_title=resolved_title,
        input_type=input_type,
        original_content=original_content,
        extracted_text=extracted_text,
        overall_verdict=overall_verdict,
        confidence_score=avg_confidence,
        confidence_label=confidence_label,
        analysis_mode=analysis_mode,
        limitations=dedup_limitations,
        claims_payload=claims_payload,
    )
    report_row = Report(
        id=str(uuid.uuid4()),
        investigation_id=inv.id,
        user_id=user.id,
        report_content={"sections": sections, "disclaimer": DISCLAIMER_TEXT},
        markdown_content=md_content,
        is_saved=False,
    )
    db.add(report_row)
    db.commit()
    db.refresh(inv)
    return inv


def _normalize_verdict(val: Any) -> str:
    allowed = set(VERDICT_SEVERITY_RANK.keys())
    s = str(val or "").strip()
    if s in allowed:
        return s
    lower = s.lower()
    for candidate in allowed:
        if candidate.lower() == lower:
            return candidate
    return "Insufficient Evidence"


def _aggregate_overall_verdict(claims_payload: List[Dict[str, Any]]) -> str:
    if not claims_payload:
        return "Insufficient Evidence"
    verdicts = [c["verdict"] for c in claims_payload]
    # If mix of Verified and Inaccurate/Misleading across subclaims -> Partially True or Misleading
    if "Verified" in verdicts and any(v in {"Factually False", "Misleading"} for v in verdicts):
        return "Partially True" if "Factually False" not in verdicts else "Misleading"
    return max(verdicts, key=lambda v: VERDICT_SEVERITY_RANK.get(v, 0))


def _confidence_label(score: float) -> str:
    if score >= 80:
        return "High"
    if score >= 58:
        return "Moderate"
    return "Low / Uncertain"


def _derive_title(text: str, meta: Dict[str, Any]) -> str:
    if meta.get("page_title"):
        return str(meta["page_title"])[:140]
    if meta.get("filename"):
        return f"Document Analysis: {meta['filename']}"[:140]
    clean = text.replace("\n", " ").strip()
    return (clean[:92] + "...") if len(clean) > 95 else clean
