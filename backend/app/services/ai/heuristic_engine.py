import re
from typing import Any, Dict, List

from app.services.ai.base import AIProvider


class HeuristicRAGProvider(AIProvider):
    """
    Transparent deterministic + local RAG verification engine used when external LLM API keys
    are absent or heuristic mode is explicitly selected. Never fabricates sources or pretends to be an external LLM.
    """

    provider_name = "heuristic_rag"

    def analyze_claim(
        self,
        claim_text: str,
        category: str,
        retrieved_evidence: List[Dict[str, Any]],
        math_checks: List[Dict[str, Any]],
        manipulation_flags: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        lower = claim_text.lower()
        supporting = [e for e in retrieved_evidence if e["evidence_type"] == "supporting"]
        contradicting = [e for e in retrieved_evidence if e["evidence_type"] == "contradicting"]
        contextual = [e for e in retrieved_evidence if e["evidence_type"] == "contextual"]

        math_false = [m for m in math_checks if m.get("is_accurate") is False]
        math_true = [m for m in math_checks if m.get("is_accurate") is True]
        high_flags = [f for f in manipulation_flags if f.get("severity") == "high"]
        med_flags = [f for f in manipulation_flags if f.get("severity") == "medium"]

        is_outdated_flag = any(f.get("pattern_id") == "outdated_news_as_current" for f in manipulation_flags)
        is_opinion = bool(
            re.search(r"\b(i\s+think|in\s+my\s+opinion|i\s+believe|personally|feels\s+like|satire|parody|meme)\b", lower)
        ) and not (math_false or contradicting or high_flags)

        # Decision matrix honoring AI guardrails:
        # Never classify as Factually False merely because supporting evidence wasn't found.
        if is_outdated_flag:
            verdict = "Outdated"
            confidence = 82.0
        elif is_opinion:
            verdict = "Satirical or Opinion-Based"
            confidence = 74.0
        elif supporting and (contradicting or math_false or high_flags):
            verdict = "Partially True" if not math_false and len(high_flags) == 0 else "Misleading"
            confidence = 84.0
        elif contradicting and (math_false or high_flags):
            verdict = "Factually False"
            confidence = 91.0
        elif math_false:
            verdict = "Factually False" if len(math_checks) == len(math_false) and not supporting else "Misleading"
            confidence = 92.0
        elif high_flags:
            verdict = "Misleading" if not contradicting else "Factually False"
            confidence = 84.0
        elif contradicting:
            verdict = "Factually False"
            confidence = 86.0
        elif supporting and not med_flags:
            verdict = "Verified"
            confidence = min(93.0, 76.0 + len(supporting) * 7.0)
        elif math_true and not med_flags and not high_flags:
            verdict = "Verified"
            confidence = 88.0
        elif med_flags:
            verdict = "Misleading"
            confidence = 73.0
        elif not supporting and not contradicting:
            # Distinguish vague/unverified promotional assertion vs neutral factual assertion lacking live data
            has_unverified_numeric = bool(re.search(r"(\d+(?:\.\d+)?%|[₹$€]\s*\d+)", claim_text))
            has_promotional = bool(re.search(r"\b(best|top|secret|guaranteed|sure|multibagger|skyrocket)\b", lower))
            if has_promotional or (has_unverified_numeric and len(contextual) == 0):
                verdict = "Unsupported"
                confidence = 58.0
            else:
                verdict = "Insufficient Evidence"
                confidence = 44.0
        else:
            verdict = "Insufficient Evidence"
            confidence = 48.0

        what_accurate_parts: List[str] = []
        what_inaccurate_parts: List[str] = []
        missing_parts: List[str] = []

        if supporting:
            pubs = ", ".join(dict.fromkeys(e["publisher"] for e in supporting))
            what_accurate_parts.append(
                f"Corroborated elements align with authoritative guidance from {pubs}: {supporting[0]['extracted_snippet'][:160]}..."
            )
        if math_true:
            what_accurate_parts.append(math_true[0]["computed_summary"])

        if math_false:
            for mc in math_false:
                what_inaccurate_parts.append(f"{mc['title']}: {mc['claimed_summary']} However, {mc['computed_summary']}")
        if contradicting:
            for ev in contradicting:
                what_inaccurate_parts.append(f"Contradicted by {ev['publisher']} ({ev['publication_date']}): {ev['stance_summary']}")
        for flag in high_flags + med_flags:
            what_inaccurate_parts.append(f"{flag['title']}: {flag['why_suspicious']}")
            missing_parts.append(flag["missing_information"])

        if not what_inaccurate_parts and verdict in {"Insufficient Evidence", "Unsupported"}:
            missing_parts.append(
                "No primary regulatory notice or verifiable numerical proof in the local RAG corpus confirms or refutes this claim. Independent primary-source verification is required."
            )

        explanation_bits: List[str] = [
            f"Assessment Mode: Deterministic Financial Verification + Local Regulatory RAG (verdict: {verdict})."
        ]
        if what_accurate_parts:
            explanation_bits.append("Accurate/Supported elements: " + " ".join(what_accurate_parts))
        if what_inaccurate_parts:
            explanation_bits.append("Inaccurate or Misleading elements: " + " ".join(what_inaccurate_parts))
        if not what_accurate_parts and not what_inaccurate_parts and contextual:
            explanation_bits.append(
                f"Related regulatory context retrieved from {contextual[0]['publisher']}, but direct primary proof for the exact claim parameters is incomplete."
            )

        return {
            "verdict": verdict,
            "confidence_score": round(confidence, 1),
            "explanation": " ".join(explanation_bits),
            "what_is_accurate": " ".join(what_accurate_parts) if what_accurate_parts else None,
            "what_is_inaccurate": " ".join(what_inaccurate_parts) if what_inaccurate_parts else None,
            "missing_context": " ".join(dict.fromkeys(missing_parts)) if missing_parts else None,
            "span_overrides": [],
        }
