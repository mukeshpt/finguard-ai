from typing import Optional

from app.core.config import get_settings
from app.services.ai.base import AIProvider
from app.services.ai.gemini_provider import GeminiAIProvider
from app.services.ai.heuristic_engine import HeuristicRAGProvider
from app.services.ai.openai_provider import OpenAIProvider


def get_ai_provider(override: Optional[str] = None) -> tuple[AIProvider, Optional[str]]:
    """
    Resolve configured AI provider cleanly. Returns (provider_instance, configuration_notice_or_None).
    """
    settings = get_settings()
    choice = (override or settings.ai_provider or "auto").lower().strip()

    if choice == "gemini":
        if settings.gemini_api_key.strip():
            return GeminiAIProvider(), None
        return HeuristicRAGProvider(), (
            "Gemini provider requested, but GEMINI_API_KEY is not configured. "
            "Running in explicitly labeled Heuristic + Local RAG Mode."
        )

    if choice == "openai":
        if settings.openai_api_key.strip():
            return OpenAIProvider(), None
        return HeuristicRAGProvider(), (
            "OpenAI provider requested, but OPENAI_API_KEY is not configured. "
            "Running in explicitly labeled Heuristic + Local RAG Mode."
        )

    if choice == "auto":
        if settings.gemini_api_key.strip():
            return GeminiAIProvider(), None
        if settings.openai_api_key.strip():
            return OpenAIProvider(), None
        return HeuristicRAGProvider(), (
            "No external LLM API key (GEMINI_API_KEY or OPENAI_API_KEY) is configured. "
            "FinGuard AI is operating in Deterministic Math + Local RAG Mode rather than external LLM inference."
        )

    return HeuristicRAGProvider(), (
        "Running in explicit Deterministic Math + Local RAG Mode (heuristic)."
    )
