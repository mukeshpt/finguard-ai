import re
from typing import Any, Dict, Tuple

from app.services.ingestion.sanitizer import sanitize_untrusted_text


def process_text_input(text: str) -> Tuple[str, Dict[str, Any]]:
    """Normalize plain text financial claims and record sanitization metadata."""
    cleaned, warnings = sanitize_untrusted_text(text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip() if "\n" not in cleaned else cleaned
    if len(cleaned) < 5:
        raise ValueError("Please provide at least 5 characters of financial text to analyze.")
    return cleaned, {
        "input_channel": "text",
        "char_count": len(cleaned),
        "sanitization_warnings": warnings,
    }
