from typing import Any, Dict, List

from app.schemas.report import ReportSection


DISCLAIMER_TEXT = (
    "FinGuard AI provides informational and analytical assistance. Its assessments may contain errors "
    "and should not be treated as financial, investment, tax, or legal advice. Always independently verify "
    "important financial information using authoritative sources."
)


def build_structured_report(
    investigation_title: str,
    input_type: str,
    original_content: str,
    extracted_text: str,
    overall_verdict: str,
    confidence_score: float,
    confidence_label: str,
    analysis_mode: str,
    limitations: List[str],
    claims_payload: List[Dict[str, Any]],
) -> tuple[List[Dict[str, Any]], str]:
    """
    Assemble the 13-section structured investigation report, explicitly separating
    factual records, deterministic Python math, retrieved evidence, and AI/analytical assessments.
    """
    all_evidence = []
    supporting_ev = []
    contradicting_ev = []
    all_math = []
    all_flags = []

    for c in claims_payload:
        for ev in c.get("evidence", []):
            all_evidence.append(ev)
            if ev["evidence_type"] == "supporting":
                supporting_ev.append(ev)
            elif ev["evidence_type"] == "contradicting":
                contradicting_ev.append(ev)
        all_math.extend(c.get("math_checks", []))
        all_flags.extend(c.get("manipulation_flags", []))

    # Deduplicate evidence by source_title + source_url
    dedup_evidence = []
    seen_ev_keys = set()
    for ev in all_evidence:
        key = (ev["source_title"], ev["source_url"])
        if key not in seen_ev_keys:
            seen_ev_keys.add(key)
            dedup_evidence.append(ev)

    sections: List[ReportSection] = [
        ReportSection(
            section_number=1,
            title="Investigation Overview",
            summary=f"Verdict: {overall_verdict} ({confidence_score:.1f}% {confidence_label} confidence) via {analysis_mode}.",
            details={
                "investigation_title": investigation_title,
                "input_type": input_type,
                "claims_extracted": len(claims_payload),
                "evidence_sources_examined": len(dedup_evidence),
                "analysis_mode": analysis_mode,
                "limitations": limitations,
            },
            fact_vs_ai_label="Factual Record",
        ),
        ReportSection(
            section_number=2,
            title="Original Financial Claim",
            summary="Verbatim user submission and sanitized extracted content.",
            details={
                "original_content": original_content,
                "extracted_text": extracted_text,
            },
            fact_vs_ai_label="Factual Record",
        ),
        ReportSection(
            section_number=3,
            title="Extracted Individual Claims & Part-by-Part Accuracy",
            summary=f"{len(claims_payload)} atomic financial statement(s) decomposed into span-level accuracy annotations.",
            details=[
                {
                    "claim_text": c["claim_text"],
                    "category": c["category"],
                    "verdict": c["verdict"],
                    "confidence_score": c["confidence_score"],
                    "what_is_accurate": c.get("what_is_accurate"),
                    "what_is_inaccurate": c.get("what_is_inaccurate"),
                    "spans": c.get("spans", []),
                }
                for c in claims_payload
            ],
            fact_vs_ai_label="AI / Analytical Assessment",
        ),
        ReportSection(
            section_number=4,
            title="Final Verdict",
            summary=f"Overall Assessment: {overall_verdict}",
            details={
                "overall_verdict": overall_verdict,
                "category_breakdown": list(dict.fromkeys(c["category"] for c in claims_payload)),
            },
            fact_vs_ai_label="AI / Analytical Assessment",
        ),
        ReportSection(
            section_number=5,
            title="Confidence Assessment",
            summary=f"{confidence_score:.1f}% ({confidence_label}) — calibrated against source tier, deterministic math proofs, and evidence coverage.",
            details={
                "confidence_score": confidence_score,
                "confidence_label": confidence_label,
                "uncertainty_disclosures": limitations,
            },
            fact_vs_ai_label="AI / Analytical Assessment",
        ),
        ReportSection(
            section_number=6,
            title="Detailed Reasoning",
            summary="Claim-by-claim synthesis explaining what is accurate, what is inaccurate, and what context is missing.",
            details=[
                {
                    "claim_text": c["claim_text"],
                    "explanation": c["explanation"],
                    "missing_context": c.get("missing_context"),
                }
                for c in claims_payload
            ],
            fact_vs_ai_label="AI / Analytical Assessment",
        ),
        ReportSection(
            section_number=7,
            title="Supporting Evidence",
            summary=f"{len(supporting_ev)} supporting regulatory/statistical source match(es).",
            details=supporting_ev,
            fact_vs_ai_label="Retrieved Evidence",
        ),
        ReportSection(
            section_number=8,
            title="Contradicting Evidence",
            summary=f"{len(contradicting_ev)} contradicting regulatory/statistical source match(es).",
            details=contradicting_ev,
            fact_vs_ai_label="Retrieved Evidence",
        ),
        ReportSection(
            section_number=9,
            title="Source Credibility Analysis",
            summary="Multi-factor evaluation across authority, transparency, freshness, primary vs. secondary origin, expertise, and evidence quality.",
            details=[
                {
                    "publisher": ev["publisher"],
                    "source_title": ev["source_title"],
                    "credibility_score": ev["credibility_score"],
                    "credibility_tier": ev["credibility_tier"],
                    "publication_date": ev["publication_date"],
                    "is_primary_source": ev["is_primary_source"],
                    "is_outdated": ev["is_outdated"],
                    "credibility_breakdown": ev["credibility_breakdown"],
                }
                for ev in dedup_evidence
            ],
            fact_vs_ai_label="Retrieved Evidence",
        ),
        ReportSection(
            section_number=10,
            title="Financial and Mathematical Analysis",
            summary=f"{len(all_math)} deterministic Python numerical check(s) executed.",
            details=all_math,
            fact_vs_ai_label="Deterministic Math",
        ),
        ReportSection(
            section_number=11,
            title="Identified Manipulation Techniques",
            summary=f"{len(all_flags)} manipulation or misinformation indicator(s) detected.",
            details=all_flags,
            fact_vs_ai_label="AI / Analytical Assessment",
        ),
        ReportSection(
            section_number=12,
            title="What Users Should Know",
            summary="Independent verification checklist and regulatory consumer guidance.",
            details={
                "verification_checklist": list(
                    dict.fromkeys(
                        [f["what_to_verify"] for f in all_flags if f.get("what_to_verify")]
                        + [
                            "Verify institutional registrations directly on SEBI (sebi.gov.in), RBI (rbi.org.in), IRDAI (irdai.gov.in), or SEC (investor.gov).",
                            "Check official publication dates to ensure historical circulars are not being recycled as breaking rules.",
                        ]
                    )
                ),
                "disclaimer": DISCLAIMER_TEXT,
            },
            fact_vs_ai_label="Advisory Notice",
        ),
        ReportSection(
            section_number=13,
            title="Sources and References",
            summary=f"{len(dedup_evidence)} traceable institutional reference(s).",
            details=[
                {
                    "title": ev["source_title"],
                    "publisher": ev["publisher"],
                    "publication_date": ev["publication_date"],
                    "url": ev["source_url"],
                    "stance": ev["evidence_type"],
                }
                for ev in dedup_evidence
            ],
            fact_vs_ai_label="Retrieved Evidence",
        ),
    ]

    sections_dicts = [s.model_dump() for s in sections]
    md = _render_markdown_report(investigation_title, overall_verdict, confidence_score, confidence_label, analysis_mode, sections_dicts)
    return sections_dicts, md


def _render_markdown_report(
    title: str,
    verdict: str,
    confidence: float,
    confidence_label: str,
    mode: str,
    sections: List[Dict[str, Any]],
) -> str:
    lines = [
        f"# FinGuard AI Investigation Report: {title}",
        "",
        f"- **Final Verdict:** {verdict}",
        f"- **Confidence:** {confidence:.1f}% ({confidence_label})",
        f"- **Analysis Mode:** {mode}",
        "",
    ]
    for sec in sections:
        lines.append(f"## {sec['section_number']}. {sec['title']} [{sec['fact_vs_ai_label']}]")
        lines.append(sec["summary"])
        lines.append("")
    lines.append("---")
    lines.append(f"**Disclaimer:** {DISCLAIMER_TEXT}")
    return "\n".join(lines)
