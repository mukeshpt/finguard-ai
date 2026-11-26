from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import KnowledgeDocument
from app.db.session import get_db


router = APIRouter(prefix="/evidence", tags=["Evidence Explorer"])


@router.get("/sources")
def list_evidence_sources(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    jurisdiction: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(KnowledgeDocument)
    if category and category != "All":
        query = query.filter(KnowledgeDocument.category == category)
    if jurisdiction and jurisdiction != "All":
        query = query.filter(KnowledgeDocument.jurisdiction == jurisdiction)
    if q:
        pat = f"%{q.strip()}%"
        query = query.filter(
            (KnowledgeDocument.title.ilike(pat))
            | (KnowledgeDocument.publisher.ilike(pat))
            | (KnowledgeDocument.content.ilike(pat))
        )

    docs = query.order_by(KnowledgeDocument.credibility_score.desc()).all()
    settings = get_settings()
    return {
        "search_provider": settings.search_provider,
        "live_search_enabled": settings.search_provider == "tavily" and bool(settings.tavily_api_key.strip()),
        "total_sources": len(docs),
        "sources": [
            {
                "id": d.id,
                "title": d.title,
                "publisher": d.publisher,
                "source_url": d.source_url,
                "publication_date": d.publication_date,
                "jurisdiction": d.jurisdiction,
                "category": d.category,
                "credibility_tier": d.credibility_tier,
                "credibility_score": d.credibility_score,
                "is_primary_source": d.is_primary_source,
                "content": d.content,
                "key_facts": d.key_facts_json or [],
            }
            for d in docs
        ],
    }
