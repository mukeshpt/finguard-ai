import io
from typing import Any, Dict, List, Tuple

from pypdf import PdfReader

from app.services.ingestion.sanitizer import sanitize_untrusted_text


def extract_text_from_document(file_bytes: bytes, filename: str) -> Tuple[str, Dict[str, Any]]:
    """Extract readable text and metadata from uploaded PDF or plain-text documents."""
    lower = (filename or "").lower()
    if lower.endswith(".pdf"):
        return _extract_pdf(file_bytes, filename)

    # Plain-text / markdown / csv
    try:
        decoded = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        decoded = file_bytes.decode("latin-1", errors="replace")

    cleaned, warnings = sanitize_untrusted_text(decoded)
    if len(cleaned) < 10:
        raise ValueError("Uploaded text document contains insufficient readable text.")

    return cleaned[:20000], {
        "input_channel": "document_text",
        "filename": filename,
        "char_count": len(cleaned),
        "sanitization_warnings": warnings,
    }


def _extract_pdf(file_bytes: bytes, filename: str) -> Tuple[str, Dict[str, Any]]:
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError("Uploaded PDF file is corrupted or unreadable.") from exc

    if reader.is_encrypted:
        raise ValueError("Encrypted or password-protected PDFs cannot be processed automatically.")

    pages_text: List[str] = []
    max_pages = min(len(reader.pages), 25)
    for idx in range(max_pages):
        page_txt = reader.pages[idx].extract_text() or ""
        if page_txt.strip():
            pages_text.append(f"[Page {idx + 1}] {page_txt.strip()}")

    combined = "\n\n".join(pages_text)
    cleaned, warnings = sanitize_untrusted_text(combined)
    if len(cleaned) < 15:
        raise ValueError(
            "PDF contains no extractable text layer (it may be a scanned image PDF — try uploading a screenshot to Image OCR instead)."
        )

    meta = reader.metadata or {}
    return cleaned[:20000], {
        "input_channel": "pdf",
        "filename": filename,
        "page_count": len(reader.pages),
        "pages_processed": max_pages,
        "pdf_title": str(meta.get("/Title", "") or "").strip() or None,
        "pdf_author": str(meta.get("/Author", "") or "").strip() or None,
        "char_count": len(cleaned),
        "sanitization_warnings": warnings,
    }
