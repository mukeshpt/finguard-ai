import re
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import httpx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import KnowledgeDocument
from app.services.analysis.source_intelligence import evaluate_source_credibility


@dataclass
class DocumentChunk:
    doc_id: str
    title: str
    publisher: str
    source_url: str
    publication_date: str
    category: str
    credibility_tier: str
    is_primary_source: bool
    chunk_text: str
    key_facts: List[str]


def chunk_document_text(text: str, chunk_size: int = 520, overlap: int = 90) -> List[str]:
    """Split long regulatory/evidence documents into overlapping semantic chunks."""
    words = text.split()
    if not words:
        return []
    if len(words) <= 90:
        return [text]

    chunks: List[str] = []
    step_words = max(40, int(chunk_size / 6) - int(overlap / 6))
    window_words = max(60, int(chunk_size / 6))
    idx = 0
    while idx < len(words):
        segment = " ".join(words[idx : idx + window_words]).strip()
        if segment:
            chunks.append(segment)
        if idx + window_words >= len(words):
            break
        idx += step_words
    return chunks


def retrieve_evidence_for_claim(
    db: Session,
    claim_text: str,
    category: str,
    top_k: int = 4,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """
    Execute RAG retrieval pipeline:
    1. Load knowledge corpus from DB -> process & chunk with provenance.
    2. Compute TF-IDF vector embeddings & cosine similarity against the claim.
    3. Optionally augment with configured external search provider (Tavily) if active & online.
    4. Score source credibility & classify stance (supporting / contradicting / contextual).
    """
    settings = get_settings()
    limitations: List[str] = []

    docs = db.query(KnowledgeDocument).all()
    chunks: List[DocumentChunk] = []
    for doc in docs:
        doc_chunks = chunk_document_text(doc.content)
        for ch in doc_chunks:
            chunks.append(
                DocumentChunk(
                    doc_id=doc.id,
                    title=doc.title,
                    publisher=doc.publisher,
                    source_url=doc.source_url,
                    publication_date=doc.publication_date,
                    category=doc.category,
                    credibility_tier=doc.credibility_tier,
                    is_primary_source=doc.is_primary_source,
                    chunk_text=ch,
                    key_facts=list(doc.key_facts_json or []),
                )
            )

    # Optional Live Search Retrieval (only when explicitly configured with credentials)
    live_chunks, live_note = _optional_live_search(claim_text, settings)
    if live_note:
        limitations.append(live_note)
    chunks.extend(live_chunks)

    if not chunks:
        limitations.append("Knowledge base returned zero indexed chunks.")
        return [], limitations

    corpus_texts = [f"{c.title} {c.category} {c.chunk_text}" for c in chunks]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=1)
    matrix = vectorizer.fit_transform(corpus_texts + [claim_text])
    claim_vec = matrix[-1]
    doc_vecs = matrix[:-1]
    sims = cosine_similarity(claim_vec, doc_vecs).flatten()

    # Combine cosine similarity with domain category & entity overlap bonus
    lower_claim = claim_text.lower()
    scored_chunks: List[Tuple[float, DocumentChunk]] = []
    seen_doc_ids = set()
    for sim, ch in zip(sims, chunks):
        bonus = 0.08 if ch.category.lower() == category.lower() else 0.0
        for kw in ("rbi", "sebi", "crypto", "bitcoin", "tax", "115bbh", "loan", "apr", "irdai", "pib", "inflation", "fd", "2000", "demonet", "guaranteed", "mutual fund"):
            if kw in lower_claim and kw in ch.chunk_text.lower():
                bonus += 0.05
        combined = float(sim) + bonus
        scored_chunks.append((combined, ch))

    scored_chunks.sort(key=lambda x: x[0], reverse=True)

    retrieved: List[Dict[str, Any]] = []
    for score, ch in scored_chunks:
        if score < 0.06 and len(retrieved) >= 1:
            continue
        if ch.doc_id in seen_doc_ids:
            continue
        seen_doc_ids.add(ch.doc_id)

        cred_score, tier, is_outdated, breakdown = evaluate_source_credibility(
            source_url=ch.source_url,
            publisher=ch.publisher,
            publication_date=ch.publication_date,
            is_primary_source=ch.is_primary_source,
            evidence_quality_hint=min(96.0, 68.0 + score * 45.0),
        )
        evidence_type, stance_summary = _assess_stance(claim_text, ch)
        retrieved.append({
            "id": f"ev-{uuid.uuid4().hex[:10]}",
            "source_title": ch.title,
            "source_url": ch.source_url,
            "publisher": ch.publisher,
            "publication_date": ch.publication_date,
            "evidence_type": evidence_type,
            "stance_summary": stance_summary,
            "extracted_snippet": ch.chunk_text[:450],
            "relevance": round(min(99.0, max(12.0, score * 115.0)), 1),
            "credibility_score": cred_score,
            "credibility_tier": tier,
            "is_primary_source": ch.is_primary_source,
            "is_outdated": is_outdated,
            "credibility_breakdown": breakdown,
            "key_facts": ch.key_facts,
        })
        if len(retrieved) >= top_k:
            break

    return retrieved, limitations


def _optional_live_search(claim_text: str, settings: Any) -> Tuple[List[DocumentChunk], Optional[str]]:
    provider = (settings.search_provider or "local_rag").lower().strip()
    if provider == "tavily" and settings.tavily_api_key.strip():
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": settings.tavily_api_key,
                        "query": f"{claim_text[:200]} site:rbi.org.in OR site:sebi.gov.in OR site:pib.gov.in OR site:imf.org OR site:sec.gov",
                        "max_results": 3,
                        "search_depth": "basic",
                    },
                )
                resp.raise_for_status()
                results = resp.json().get("results", [])
                live_chunks = [
                    DocumentChunk(
                        doc_id=f"live-{uuid.uuid4().hex[:8]}",
                        title=r.get("title", "Live Search Result"),
                        publisher=r.get("url", "").split("/")[2] if "://" in r.get("url", "") else "External Web",
                        source_url=r.get("url", ""),
                        publication_date="Live Web Retrieval",
                        category="Live Verification",
                        credibility_tier="Evaluated Dynamically",
                        is_primary_source=False,
                        chunk_text=r.get("content", "")[:500],
                        key_facts=[],
                    )
                    for r in results
                    if r.get("content") and r.get("url")
                ]
                return live_chunks, None
        except Exception as exc:
            return [], f"Live Tavily search could not be reached ({type(exc).__name__}); falling back to verified local regulatory RAG corpus."

    return [], (
        "Live web search API is not configured (SEARCH_PROVIDER=local_rag). "
        "Evidence retrieval used FinGuard's local curated regulatory corpus (RBI, SEBI, Ministry of Finance, PIB, IRDAI, IMF, World Bank, OECD, SEC). "
        "Verify real-time ticker prices or breaking circular numbers on official portals."
    )


def _assess_stance(claim_text: str, chunk: DocumentChunk) -> Tuple[str, str]:
    lower_claim = claim_text.lower()
    lower_chunk = chunk.chunk_text.lower()

    # Contradiction patterns between misleading claim keywords and regulatory safeguards
    contradict_triggers = [
        (r"\b(guaranteed|assured|risk[-\s]?free|double\s+(?:your\s+)?money|100%\s*safe)\b", r"(prohibit|cannot guarantee|subject to market risk|fraud|ponzi|no assured)"),
        (r"(?:\b(?:tax[-\s]?free|zero\s+tax)\b.{0,40}\b(?:crypto|bitcoin|vda)\b|\b(?:crypto|bitcoin|vda)\b.{0,40}\b(?:tax[-\s]?free|zero\s+tax)\b)", r"(30%\s*tax|115bbh|1%\s*tds|not\s+tax[-\s]?free)"),
        (r"\b(crypto|bitcoin)\b.{0,40}\b(legal\s+tender|rbi\s+backed|rbi\s+approved)\b", r"(not\s+legal\s+tender|not\s+issued\s+by\s+rbi|caution)"),
        (r"\b(flat\s+rate|0%\s+interest|zero\s+cost)\b", r"(reducing\s+balance|effective\s+annual|apr|key\s+fact\s+statement|processing\s+fee)"),
        (r"\b(free\s+cash|free\s+money|direct\s+transfer\s+for\s+all|aadhaar\s+loan\s+gift)\b", r"(fake|hoax|pib\s+fact\s+check|phishing|no\s+such\s+scheme)"),
        (r"\b(breaking|today|from\s+tomorrow)\b.{0,50}\b(2016|2019|2020|2021|2022|2023)\b", r"(withdrawn|historical|2023|2016|archived|superseded)"),
    ]
    for claim_pat, doc_pat in contradict_triggers:
        if re.search(claim_pat, lower_claim) and re.search(doc_pat, lower_chunk):
            return (
                "contradicting",
                f"{chunk.publisher} documentation directly contradicts key assertions in this claim.",
            )

    # Support triggers for accurate regulatory facts (e.g., DICGC ₹5 lakh insurance, Section 115BBH 30% crypto tax, RBI 4% ± 2% CPI target, SEBI mutual fund market risk)
    support_triggers = [
        (r"(5\s*lakh|500,000|₹\s*5\s*lakh).{0,40}(dicgc|deposit\s+insurance)", r"(5\s*lakh|dicgc|deposit\s+insurance)"),
        (r"(30%|115bbh|1%\s*tds).{0,40}(crypto|vda|virtual\s+digital)", r"(30%|115bbh|194s|virtual\s+digital)"),
        (r"(4%|inflation\s+target|2%\s*to\s*6%|±\s*2%)", r"(4\s*percent|2\s*percent|6\s*percent|monetary\s+policy\s+framework)"),
        (r"(subject\s+to\s+market\s+risk|no\s+guaranteed\s+return|past\s+performance)", r"(subject\s+to\s+market\s+risk|cannot\s+guarantee|past\s+performance)"),
        (r"(key\s+fact\s+statement|kfs|apr)", r"(key\s+fact\s+statement|annual\s+percentage\s+rate)"),
    ]
    for claim_pat, doc_pat in support_triggers:
        if re.search(claim_pat, lower_claim) and re.search(doc_pat, lower_chunk):
            return (
                "supporting",
                f"{chunk.publisher} primary reference corroborates this specific regulatory or statistical statement.",
            )

    return (
        "contextual",
        f"Provides authoritative {chunk.publisher} regulatory context relevant to verifying this claim.",
    )
