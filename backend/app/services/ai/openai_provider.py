import json
from typing import Any, Dict, List

from app.core.config import get_settings
from app.services.ai.base import AIProvider, SYSTEM_GUARDRAIL_PROMPT
from app.services.ai.gemini_provider import _safe_parse_llm_json


class OpenAIProvider(AIProvider):
    """OpenAI API provider using official openai Python SDK."""

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.openai_api_key.strip()
        self.model = settings.openai_model
        self.provider_name = f"openai ({self.model})"

    def analyze_claim(
        self,
        claim_text: str,
        category: str,
        retrieved_evidence: List[Dict[str, Any]],
        math_checks: List[Dict[str, Any]],
        manipulation_flags: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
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
        completion = client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_GUARDRAIL_PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
            ],
        )
        raw_text = completion.choices[0].message.content or "{}"
        return _safe_parse_llm_json(raw_text)
