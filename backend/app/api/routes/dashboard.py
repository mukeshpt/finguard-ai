from collections import Counter, defaultdict
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.core.config import get_settings
from app.db.models import Investigation, User
from app.db.session import get_db
from app.schemas.dashboard import (
    ActivityItem,
    CategoryCount,
    DashboardStatsOut,
    ReliabilityTierCount,
    TimelinePoint,
    VerdictCount,
)


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _get_system_capabilities() -> dict:
    settings = get_settings()
    return {
        "ai_provider": settings.resolved_ai_provider,
        "gemini_configured": bool(settings.gemini_api_key.strip()),
        "openai_configured": bool(settings.openai_api_key.strip()),
        "ocr_engine": "RapidOCR (Local ONNX) + Pillow",
        "pdf_parser": "pypdf",
        "live_search_enabled": settings.search_provider == "tavily" and bool(settings.tavily_api_key.strip()),
        "database_dialect": "PostgreSQL" if "postgresql" in settings.database_url else "SQLite (Local Dev)",
    }


def _select_dashboard_investigations(db: Session, user: Optional[User]):
    if user:
        user_invs = (
            db.query(Investigation)
            .filter(Investigation.user_id == user.id)
            .order_by(Investigation.created_at.desc())
            .all()
        )
        if user_invs:
            is_only_demo = all(inv.is_demo for inv in user_invs)
            notice = (
                "Showing clearly labeled Demonstration Data from the Demo Analyst workspace."
                if is_only_demo
                else "Showing live metrics from your private FinGuard AI investigations."
            )
            return user_invs, is_only_demo, notice

    demos = (
        db.query(Investigation)
        .filter(Investigation.is_demo == True)
        .order_by(Investigation.created_at.desc())
        .all()
    )
    return demos, True, (
        "You have not analyzed any personal claims yet — displaying clearly labeled Demonstration Benchmark Data. "
        "Submit a financial claim in Claim Analyzer to populate your personal analytics."
    )


@router.get("/stats", response_model=DashboardStatsOut)
def get_dashboard_stats(
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    invs, is_demo_fallback, demo_notice = _select_dashboard_investigations(db, current_user)

    verdict_counter: Counter = Counter()
    category_counter: Counter = Counter()
    tier_counter: Counter = Counter()
    timeline_map = defaultdict(lambda: {"total": 0, "misleading_or_false": 0, "verified": 0})
    total_claims = 0
    conf_sum = 0.0

    for inv in invs:
        day_key = inv.created_at.strftime("%Y-%m-%d")
        timeline_map[day_key]["total"] += 1
        if inv.overall_verdict in {"Misleading", "Factually False"}:
            timeline_map[day_key]["misleading_or_false"] += 1
        elif inv.overall_verdict == "Verified":
            timeline_map[day_key]["verified"] += 1

        for cl in inv.claims:
            total_claims += 1
            conf_sum += cl.confidence_score
            verdict_counter[cl.verdict] += 1
            category_counter[cl.category] += 1

        for ev in inv.evidence_items:
            tier_counter[ev.credibility_tier] += 1

    recent_items = [
        ActivityItem(
            id=inv.id,
            title=inv.title,
            input_type=inv.input_type,
            overall_verdict=inv.overall_verdict,
            confidence_score=inv.confidence_score,
            primary_category=inv.claims[0].category if inv.claims else "Personal Finance",
            is_demo=inv.is_demo,
            created_at=inv.created_at,
        )
        for inv in invs[:8]
    ]

    timeline_points = [
        TimelinePoint(
            date=k,
            total=v["total"],
            misleading_or_false=v["misleading_or_false"],
            verified=v["verified"],
        )
        for k, v in sorted(timeline_map.items())
    ]

    return DashboardStatsOut(
        is_demo_fallback=is_demo_fallback,
        demo_notice=demo_notice,
        total_claims_analyzed=total_claims,
        total_investigations=len(invs),
        verified_claims=verdict_counter["Verified"],
        misleading_claims=verdict_counter["Misleading"],
        false_claims=verdict_counter["Factually False"],
        unsupported_or_insufficient_claims=(
            verdict_counter["Unsupported"] + verdict_counter["Insufficient Evidence"]
        ),
        outdated_or_partial_claims=(
            verdict_counter["Outdated"] + verdict_counter["Partially True"]
        ),
        average_confidence=round(conf_sum / max(1, total_claims), 1),
        verdict_distribution=[
            VerdictCount(verdict=k, count=v) for k, v in verdict_counter.most_common()
        ],
        category_distribution=[
            CategoryCount(category=k, count=v) for k, v in category_counter.most_common()
        ],
        source_reliability_distribution=[
            ReliabilityTierCount(tier=k, count=v) for k, v in tier_counter.most_common()
        ],
        activity_timeline=timeline_points,
        recent_investigations=recent_items,
        system_capabilities=_get_system_capabilities(),
    )


@router.get("/activity")
def get_dashboard_activity(
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    invs, is_demo, _ = _select_dashboard_investigations(db, current_user)
    return {
        "is_demo_fallback": is_demo,
        "items": [
            ActivityItem(
                id=inv.id,
                title=inv.title,
                input_type=inv.input_type,
                overall_verdict=inv.overall_verdict,
                confidence_score=inv.confidence_score,
                primary_category=inv.claims[0].category if inv.claims else "Personal Finance",
                is_demo=inv.is_demo,
                created_at=inv.created_at,
            )
            for inv in invs[:15]
        ],
    }
