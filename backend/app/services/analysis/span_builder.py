import re
import uuid
from typing import Any, Dict, List, Tuple


def build_claim_spans(
    claim_text: str,
    verdict: str,
    retrieved_evidence: List[Dict[str, Any]],
    math_checks: List[Dict[str, Any]],
    manipulation_flags: List[Dict[str, Any]],
    llm_span_overrides: List[Dict[str, Any]] | None = None,
) -> List[Dict[str, Any]]:
    """
    Construct exact character-offset annotations inside `claim_text` showing precisely
    WHICH parts of the claim are accurate, inaccurate, misleading, outdated, or unsupported,
    and linking each span to the specific evidence IDs and math checks that prove it.
    """
    candidates: List[Tuple[int, int, Dict[str, Any]]] = []
    supporting_ids = [e["id"] for e in retrieved_evidence if e["evidence_type"] == "supporting"]
    contradicting_ids = [e["id"] for e in retrieved_evidence if e["evidence_type"] == "contradicting"]
    all_ev_ids = [e["id"] for e in retrieved_evidence]

    # 1. LLM-suggested span overrides (validated against exact text positions)
    if llm_span_overrides:
        for ov in llm_span_overrides:
            phrase = str(ov.get("phrase", "")).strip()
            if len(phrase) < 4:
                continue
            idx = claim_text.lower().find(phrase.lower())
            if idx != -1:
                status = ov.get("status", "misleading")
                if status not in {"verified", "inaccurate", "misleading", "outdated", "unsupported", "context_missing", "opinion"}:
                    status = "misleading"
                candidates.append((
                    idx,
                    idx + len(phrase),
                    {
                        "id": f"span-{uuid.uuid4().hex[:8]}",
                        "span_text": claim_text[idx : idx + len(phrase)],
                        "start_char": idx,
                        "end_char": idx + len(phrase),
                        "status": status,
                        "issue_type": "ai_evidence_span",
                        "explanation": str(ov.get("explanation", "")),
                        "linked_evidence_ids": [eid for eid in (ov.get("evidence_ids") or []) if eid in all_ev_ids] or (contradicting_ids or supporting_ids)[:2],
                        "linked_math_ids": [mid for mid in (ov.get("math_ids") or [])],
                        "verification_note": "Identified via evidence-grounded span attribution.",
                    },
                ))

    # 2. Deterministic Math Span Matchers (highest precision for numeric inaccuracies)
    for mc in math_checks:
        ctype = mc["check_type"]
        if ctype == "sequential_percentage_math":
            pat = re.compile(
                r"(?:increased|gained|rose|up|decreased|dropped|fell|lost|down)[^.!?]{0,95}?(?:original\s+value|break\s*even|same\s+value|\d+%)",
                re.IGNORECASE,
            )
            m = pat.search(claim_text)
            if m:
                status = "verified" if mc.get("is_accurate") is True else ("inaccurate" if mc.get("is_accurate") is False else "misleading")
                candidates.append((
                    m.start(),
                    m.end(),
                    {
                        "id": f"span-{uuid.uuid4().hex[:8]}",
                        "span_text": m.group(0),
                        "start_char": m.start(),
                        "end_char": m.end(),
                        "status": status,
                        "issue_type": "percentage_manipulation",
                        "explanation": f"{mc['claimed_summary']} Deterministic Python calculation: {mc['computed_summary']}",
                        "linked_evidence_ids": [],
                        "linked_math_ids": [mc["id"]],
                        "verification_note": f"Formula: {mc['formula']}",
                    },
                ))
        elif ctype in {"periodic_return_annualization", "doubling_cagr"}:
            pat = re.compile(
                r"(?:\b(?:guarantees?|guaranteed|assured|risk[-\s]?free)\b\s+)?(?:\d+(?:\.\d+)?\s*%\s*(?:(?:per|every|a|/)\s*)?(?:daily|day|weekly|week|monthly|month)(?:\s+(?:risk[-\s]?free|assured|guaranteed))?(?:\s+(?:returns?|profit|yield|income))?|(?:double|2x|triple|3x)\s+[^.!?]{0,35}?(?:days?|weeks?|months?|years?))",
                re.IGNORECASE,
            )
            m = pat.search(claim_text)
            if m:
                candidates.append((
                    m.start(),
                    m.end(),
                    {
                        "id": f"span-{uuid.uuid4().hex[:8]}",
                        "span_text": m.group(0),
                        "start_char": m.start(),
                        "end_char": m.end(),
                        "status": "inaccurate" if mc.get("is_accurate") is False else "misleading",
                        "issue_type": "return_exaggeration",
                        "explanation": f"{mc['computed_summary']} Guaranteed or ultra-short doubling claims conflict with capital-market risk rules.",
                        "linked_evidence_ids": contradicting_ids[:2],
                        "linked_math_ids": [mc["id"]],
                        "verification_note": f"Formula: {mc['formula']}",
                    },
                ))
        elif ctype in {"flat_vs_reducing_apr", "monthly_loan_apr"}:
            pat = re.compile(
                r"\d+(?:\.\d+)?\s*%\s*(?:flat|p\.a\.\s*flat|per\s+month|monthly)[^.!?]{0,40}?(?:interest|loan|emi|rate)?",
                re.IGNORECASE,
            )
            m = pat.search(claim_text)
            if m:
                candidates.append((
                    m.start(),
                    m.end(),
                    {
                        "id": f"span-{uuid.uuid4().hex[:8]}",
                        "span_text": m.group(0),
                        "start_char": m.start(),
                        "end_char": m.end(),
                        "status": "misleading" if mc.get("is_accurate") is None else "inaccurate",
                        "issue_type": "loan_apr_distortion",
                        "explanation": mc["computed_summary"],
                        "linked_evidence_ids": (contradicting_ids or all_ev_ids)[:2],
                        "linked_math_ids": [mc["id"]],
                        "verification_note": f"Formula: {mc['formula']}",
                    },
                ))
        elif ctype == "percentage_point_vs_relative":
            pat = re.compile(
                r"from\s+\d+(?:\.\d+)?\s*%\s+to\s+\d+(?:\.\d+)?\s*%(?:[^.!?]{0,45}?(?:increase|rise|jump|drop|decrease|change|cut))?",
                re.IGNORECASE,
            )
            m = pat.search(claim_text)
            if m:
                candidates.append((
                    m.start(),
                    m.end(),
                    {
                        "id": f"span-{uuid.uuid4().hex[:8]}",
                        "span_text": m.group(0),
                        "start_char": m.start(),
                        "end_char": m.end(),
                        "status": "inaccurate" if mc.get("is_accurate") is False else "misleading",
                        "issue_type": "percentage_point_confusion",
                        "explanation": mc["computed_summary"],
                        "linked_evidence_ids": [],
                        "linked_math_ids": [mc["id"]],
                        "verification_note": f"Formula: {mc['formula']}",
                    },
                ))

    # 3. Regulatory / Fact Span Matchers (distinguishing accurate fragments from inaccurate ones in mixed claims)
    accurate_rules = [
        (
            r"(?:bank\s+deposits?[^.!?]{0,55}?insured\s+up\s+to\s+₹?\s*5\s*lakh(?:\s+by\s+dicgc)?|dicgc[^.!?]{0,45}?5\s*lakh)",
            "accurate_regulatory_fact",
            "Accurate: Under DICGC rules (RBI subsidiary), eligible bank deposits are insured up to ₹5 lakh per depositor per bank (principal + interest).",
        ),
        (
            r"(?:30%\s*(?:flat\s+)?tax[^.!?]{0,55}?(?:crypto|vda|virtual\s+digital)|section\s+115bbh[^.!?]{0,50}?30%)",
            "accurate_tax_rule",
            "Accurate: India Income Tax Act Section 115BBH taxes Virtual Digital Asset (VDA/crypto) gains at 30% plus 1% TDS under Section 194S.",
        ),
        (
            r"(?:mutual\s+fund\s+investments?\s+are\s+subject\s+to\s+market\s+risks?|past\s+performance\s+(?:is\s+not|does\s+not)\s+guarantee\s+future)",
            "accurate_disclosure",
            "Accurate: Aligns directly with mandatory SEBI investor risk-disclosure rules.",
        ),
        (
            r"(?:rbi\s+(?:inflation\s+target|flexible\s+inflation\s+targeting)[^.!?]{0,55}?4%|4%\s*(?:±|\+/-)\s*2%)",
            "accurate_macro_framework",
            "Accurate: India's Flexible Inflation Targeting framework sets CPI inflation target at 4% with a +/- 2% tolerance band (2% to 6%).",
        ),
    ]
    for pattern, issue_type, note in accurate_rules:
        m = re.search(pattern, claim_text, re.IGNORECASE)
        if m:
            candidates.append((
                m.start(),
                m.end(),
                {
                    "id": f"span-{uuid.uuid4().hex[:8]}",
                    "span_text": m.group(0),
                    "start_char": m.start(),
                    "end_char": m.end(),
                    "status": "verified",
                    "issue_type": issue_type,
                    "explanation": note,
                    "linked_evidence_ids": (supporting_ids or all_ev_ids)[:2],
                    "linked_math_ids": [],
                    "verification_note": "Supported by Tier-1 regulatory reference.",
                },
            ))

    inaccurate_rules = [
        (
            r"(?:(?:bitcoin|crypto|vda)\s+(?:profits?|gains?)\s+(?:are|is)\s+)?(?:tax[-\s]?free|zero\s+tax|0%\s+tax)(?:\s+(?:on\s+)?(?:crypto|bitcoin|vda|profits?|gains?))?",
            "inaccurate",
            "false_tax_claim",
            "Inaccurate: Crypto/VDA gains in India are subject to 30% tax (Section 115BBH) and 1% TDS (Section 194S), not tax-free.",
        ),
        (
            r"(?:rbi|sebi|govt|government)[-\s]?(?:approved|backed|guaranteed)(?:\s+(?:crypto|bitcoin|token|trading\s+pool|scheme|app))?",
            "inaccurate",
            "false_regulatory_endorsement",
            "Inaccurate: Neither RBI nor SEBI approves or guarantees private crypto pools, trading tips, or assured-return schemes.",
        ),
        (
            r"\b(?:guaranteed|assured|risk[-\s]?free|100%\s*safe|zero\s*risk)(?:\s+(?:returns?|profit|income|gains?))?",
            "inaccurate",
            "prohibited_return_guarantee",
            "Inaccurate / Prohibited Claim: Market-linked investments cannot legally offer risk-free guaranteed returns.",
        ),
        (
            r"\b(?:join\s+(?:our\s+)?(?:whatsapp|telegram)[^.!?]{0,40}|send\s+upi[^.!?]{0,30}|click\s+link\s+to\s+claim[^.!?]{0,30})\b",
            "misleading",
            "scam_funnel_cta",
            "Red Flag: Off-platform messaging groups, credential links, or direct UPI requests are hallmark fraud funnels.",
        ),
        (
            r"\b(?:breaking|today|just\s+announced|from\s+tomorrow)[^.!?]{0,60}?\b(201[4-9]|202[0-3])\b",
            "outdated",
            "stale_date_mismatch",
            "Outdated: Combines 'breaking/today' urgency with a historical calendar year.",
        ),
    ]
    for pattern, status, issue_type, note in inaccurate_rules:
        m = re.search(pattern, claim_text, re.IGNORECASE)
        if m:
            candidates.append((
                m.start(),
                m.end(),
                {
                    "id": f"span-{uuid.uuid4().hex[:8]}",
                    "span_text": m.group(0),
                    "start_char": m.start(),
                    "end_char": m.end(),
                    "status": status,
                    "issue_type": issue_type,
                    "explanation": note,
                    "linked_evidence_ids": (contradicting_ids or all_ev_ids)[:2],
                    "linked_math_ids": [],
                    "verification_note": "Contradicted by regulatory framework.",
                },
            ))

    # 4. De-overlap spans greedily (prioritizing verified/inaccurate specific spans)
    candidates.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    accepted: List[Dict[str, Any]] = []
    occupied: List[Tuple[int, int]] = []
    for start, end, span_obj in candidates:
        if start < 0 or end <= start or end > len(claim_text):
            continue
        overlaps = any(not (end <= s or start >= e) for s, e in occupied)
        if not overlaps:
            occupied.append((start, end))
            accepted.append(span_obj)

    # 5. If no specific sub-span matched (e.g. Insufficient Evidence / Opinion / clean sentence),
    # annotate the full claim cleanly so the UI always explains what part is unsupported/opinion/verified.
    if not accepted:
        fallback_status = {
            "Verified": "verified",
            "Factually False": "inaccurate",
            "Misleading": "misleading",
            "Partially True": "context_missing",
            "Outdated": "outdated",
            "Unsupported": "unsupported",
            "Insufficient Evidence": "unsupported",
            "Satirical or Opinion-Based": "opinion",
        }.get(verdict, "unsupported")
        fallback_note = {
            "verified": "Entire statement aligns with retrieved primary regulatory documentation.",
            "inaccurate": "Core factual assertion conflicts with retrieved evidence or deterministic math.",
            "misleading": "Framing omits material context, risks, or assumptions.",
            "outdated": "Temporal cues indicate historical data presented as current.",
            "unsupported": "No corroborating primary evidence found in verified sources; treat as unverified until independently checked.",
            "context_missing": "Contains partially accurate premise but omits critical qualifying conditions.",
            "opinion": "Subjective opinion, value judgment, or satirical framing rather than an objectively verifiable metric.",
        }[fallback_status]
        accepted.append({
            "id": f"span-{uuid.uuid4().hex[:8]}",
            "span_text": claim_text,
            "start_char": 0,
            "end_char": len(claim_text),
            "status": fallback_status,
            "issue_type": "whole_claim_assessment",
            "explanation": fallback_note,
            "linked_evidence_ids": all_ev_ids[:2],
            "linked_math_ids": [m["id"] for m in math_checks[:2]],
            "verification_note": "Clause-level classification.",
        })

    return accepted
