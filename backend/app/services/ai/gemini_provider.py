import json
import re
from typing import Any, Dict, List

from app.core.config import get_settings
from app.services.ai.base import AIProvider, SYSTEM_GUARDRAIL_PROMPT


class GeminiAIProvider(AIProvider):
    """Google Gemini API provider using google-genai SDK."""

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.gemini_api_key.strip()
        self.model = settings.gemini_model
        self.provider_name = f"gemini ({self.model})"

    def analyze_claim(
        self,
        claim_text: str,
        category: str,
        retrieved_evidence: List[Dict[str, Any]],
        math_checks: List[Dict[str, Any]],
        manipulation_flags: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.api_key)
        payload = {
            "category": category,
            "untrusted_claim_text": claim_text,
            "deterministic_math_checks": math_checks,
            "manipulation_flags": manipulation_flags,
            "retrieved_evidence": [
                {
                    "id": ev["id"],
                    "publisher": ev["publisher"],
                    "source_title": ev["source_title"],
                    "publication_date": ev["publication_date"],
                    "evidence_type": ev["evidence_type"],
                    "credibility_score": ev["credibility_score"],
                    "snippet": ev["extracted_snippet"],
                }
                for ev in retrieved_evidence
            ],
        }
        response = client.models.generate_content(
            model=self.model,
            contents=json.dumps(payload, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_GUARDRAIL_PROMPT,
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
        raw_text = response.text or "{}"
        return _safe_parse_llm_json(raw_text)


def _safe_parse_llm_json(raw: str) -> Dict[str, Any]:
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    data = json.loads(cleaned)
    if not isinstance(data, dict):
        raise ValueError("LLM response JSON is not an object.")
    return data
