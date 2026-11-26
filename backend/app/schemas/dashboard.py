from datetime import datetime
from typing import Dict, List

from pydantic import BaseModel


class CategoryCount(BaseModel):
    category: str
    count: int


class VerdictCount(BaseModel):
    verdict: str
    count: int


class ReliabilityTierCount(BaseModel):
    tier: str
    count: int


class TimelinePoint(BaseModel):
    date: str
    total: int
    misleading_or_false: int
    verified: int


class ActivityItem(BaseModel):
    id: str
    title: str
    input_type: str
    overall_verdict: str
    confidence_score: float
    primary_category: str
    is_demo: bool
    created_at: datetime


class DashboardStatsOut(BaseModel):
    is_demo_fallback: bool
    demo_notice: str
    total_claims_analyzed: int
    total_investigations: int
    verified_claims: int
    misleading_claims: int
    false_claims: int
    unsupported_or_insufficient_claims: int
    outdated_or_partial_claims: int
    average_confidence: float
    verdict_distribution: List[VerdictCount]
    category_distribution: List[CategoryCount]
    source_reliability_distribution: List[ReliabilityTierCount]
    activity_timeline: List[TimelinePoint]
    recent_investigations: List[ActivityItem]
    system_capabilities: Dict[str, object]
