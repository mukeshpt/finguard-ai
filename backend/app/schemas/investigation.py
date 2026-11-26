from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


VerdictType = Literal[
    "Verified",
    "Partially True",
    "Misleading",
    "Factually False",
    "Outdated",
    "Unsupported",
    "Insufficient Evidence",
    "Satirical or Opinion-Based",
]

SpanStatusType = Literal[
    "verified",
    "inaccurate",
    "misleading",
    "outdated",
    "unsupported",
    "context_missing",
    "opinion",
]


class ClaimSpanOut(BaseModel):
    id: str
    span_text: str
    start_char: int
    end_char: int
    status: SpanStatusType
    issue_type: str
    explanation: str
    linked_evidence_ids: List[str] = Field(default_factory=list)
    linked_math_ids: List[str] = Field(default_factory=list)
    verification_note: Optional[str] = None


class MathCheckOut(BaseModel):
    id: str
    check_type: str
    title: str
    is_accurate: Optional[bool] = None
    claimed_summary: str
    computed_summary: str
    formula: str
    step_by_step: List[str] = Field(default_factory=list)
    severity: str = "info"


class ManipulationFlagOut(BaseModel):
    pattern_id: str
    title: str
    category: str
    severity: Literal["high", "medium", "low"]
    what_is_suspicious: str
    why_suspicious: str
    evidence_supporting_concern: str
    missing_information: str
    what_to_verify: str


class CredibilityBreakdownOut(BaseModel):
    authority: float
    transparency: float
    freshness: float
    primary_vs_secondary: float
    domain_expertise: float
    evidence_quality: float


class EvidenceOut(BaseModel):
    id: str
    claim_id: str
    source_title: str
    source_url: str
    publisher: str
    publication_date: str
    evidence_type: Literal["supporting", "contradicting", "contextual"]
    stance_summary: str
    extracted_snippet: str
    relevance: float
    credibility_score: float
    credibility_tier: str
    is_primary_source: bool
    is_outdated: bool
    credibility_breakdown: CredibilityBreakdownOut


class ExtractedEntitiesOut(BaseModel):
    numbers: List[str] = Field(default_factory=list)
    percentages: List[str] = Field(default_factory=list)
    currencies: List[str] = Field(default_factory=list)
    dates: List[str] = Field(default_factory=list)
    organizations: List[str] = Field(default_factory=list)


class ClaimOut(BaseModel):
    id: str
    order_index: int
    claim_text: str
    category: str
    verdict: VerdictType
    confidence_score: float
    explanation: str
    what_is_accurate: Optional[str] = None
    what_is_inaccurate: Optional[str] = None
    missing_context: Optional[str] = None
    entities: ExtractedEntitiesOut
    spans: List[ClaimSpanOut] = Field(default_factory=list)
    math_checks: List[MathCheckOut] = Field(default_factory=list)
    manipulation_flags: List[ManipulationFlagOut] = Field(default_factory=list)
    evidence: List[EvidenceOut] = Field(default_factory=list)


class AnalyzeRequest(BaseModel):
    input_type: Literal["text", "url", "video"] = "text"
    content: str = Field(..., min_length=5, max_length=40000)
    title: Optional[str] = Field(default=None, max_length=240)
    ai_provider_override: Optional[Literal["auto", "gemini", "openai", "heuristic"]] = None


class InvestigationSummaryOut(BaseModel):
    id: str
    title: str
    input_type: str
    overall_verdict: str
    confidence_score: float
    confidence_label: str
    analysis_mode: str
    is_demo: bool
    is_saved: bool
    claim_count: int
    primary_category: str
    created_at: datetime


class InvestigationDetailOut(BaseModel):
    id: str
    user_id: str
    title: str
    input_type: str
    original_content: str
    extracted_text: str
    source_url: Optional[str] = None
    source_filename: Optional[str] = None
    status: str
    overall_verdict: str
    confidence_score: float
    confidence_label: str
    analysis_mode: str
    is_demo: bool
    is_saved: bool
    is_shared: bool
    share_token: Optional[str] = None
    limitations: List[str] = Field(default_factory=list)
    disclaimer: str
    extraction_metadata: Dict[str, Any] = Field(default_factory=dict)
    claims: List[ClaimOut] = Field(default_factory=list)
    report_id: Optional[str] = None
    created_at: datetime
