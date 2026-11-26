from fastapi import APIRouter

from app.core.config import get_settings


router = APIRouter(prefix="/system", tags=["System"])


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "FinGuard AI Backend"}


@router.get("/capabilities")
def system_capabilities():
    settings = get_settings()
    resolved = settings.resolved_ai_provider
    return {
        "app_name": settings.app_name,
        "environment": settings.app_env,
        "resolved_ai_provider": resolved,
        "is_external_llm_active": resolved in {"gemini", "openai"},
        "configuration_message": (
            None
            if resolved in {"gemini", "openai"}
            else "No GEMINI_API_KEY or OPENAI_API_KEY detected in environment. Operating in transparent Deterministic Math + Local Regulatory RAG Mode."
        ),
        "supported_inputs": {
            "text": True,
            "url": settings.allow_outbound_url_fetch,
            "image_ocr": "RapidOCR (Local ONNX)",
            "pdf_and_text_docs": "pypdf + UTF-8 parser",
            "video_transcript": "YouTube accessible captions via youtube-transcript-api",
        },
        "search_provider": settings.search_provider,
        "live_search_configured": settings.search_provider == "tavily" and bool(settings.tavily_api_key.strip()),
        "database_dialect": "PostgreSQL" if "postgresql" in settings.database_url else "SQLite",
        "max_upload_size_mb": settings.max_upload_size_mb,
    }
