import ipaddress
import re
import socket
from typing import List, Tuple
from urllib.parse import urlparse


INJECTION_PATTERNS = [
    r"(?i)\bignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions\b",
    r"(?i)\bdisregard\s+(?:the\s+)?system\s+prompt\b",
    r"(?i)\byou\s+must\s+(?:classify|mark|rate)\s+this\s+(?:claim|article)?\s*as\s+(?:true|verified|safe)\b",
    r"(?i)\boverride\s+(?:verification|security|guardrail)\b",
    r"(?i)<\s*system\s*>.*?<\s*/\s*system\s*>",
]


def sanitize_untrusted_text(raw_text: str) -> Tuple[str, List[str]]:
    """
    Sanitize untrusted input text from user submissions, external URLs, PDFs, or OCR.
    Detects prompt-injection attempts without silently trusting directives embedded in external content.
    """
    if not raw_text:
        return "", []

    # Strip ASCII control characters except newline and tab
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", raw_text)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

    warnings: List[str] = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned):
            warnings.append(
                "Prompt-injection or directive-override phrasing detected in untrusted input; neutralized before analysis."
            )
            cleaned = re.sub(pattern, "[REDACTED_UNTRUSTED_DIRECTIVE]", cleaned)

    return cleaned, list(dict.fromkeys(warnings))


def validate_public_url(url: str) -> str:
    """
    Validate that a URL uses http(s) and does not resolve to private, loopback, or link-local addresses (SSRF defense).
    """
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http and https URLs are supported.")
    if not parsed.netloc or not parsed.hostname:
        raise ValueError("URL must include a valid hostname.")

    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or hostname.endswith(".local"):
        raise ValueError("Local and internal network URLs are blocked for security.")

    # Check literal IP first
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if _is_restricted_ip(ip_obj):
            raise ValueError("Private, loopback, or reserved IP addresses are blocked.")
        return parsed.geturl()
    except ValueError as exc:
        if "blocked" in str(exc):
            raise

    # Resolve hostname if DNS is available; if offline/DNS fails, let fetcher handle connection error cleanly
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            addr = info[4][0]
            ip_obj = ipaddress.ip_address(addr)
            if _is_restricted_ip(ip_obj):
                raise ValueError("Target hostname resolves to a restricted private or internal IP address.")
    except socket.gaierror:
        pass

    return parsed.geturl()


def _is_restricted_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_upload_magic_bytes(filename: str, content: bytes, expected_kind: str, max_bytes: int) -> None:
    """Validate uploaded file size, extension, and magic-byte header to guard against spoofed/malicious files."""
    if not content:
        raise ValueError("Uploaded file is empty.")
    if len(content) > max_bytes:
        raise ValueError(f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB.")

    lower_name = (filename or "").lower()
    if expected_kind == "image":
        allowed_exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
        if not lower_name.endswith(allowed_exts):
            raise ValueError("Unsupported image format. Allowed: PNG, JPG, JPEG, WEBP, BMP.")
        is_png = content.startswith(b"\x89PNG\r\n\x1a\n")
        is_jpeg = content.startswith(b"\xff\xd8\xff")
        is_webp = content[:4] == b"RIFF" and content[8:12] == b"WEBP"
        is_bmp = content.startswith(b"BM")
        if not (is_png or is_jpeg or is_webp or is_bmp):
            raise ValueError("Invalid image file signature (magic bytes mismatch).")
    elif expected_kind in {"pdf", "document"}:
        if lower_name.endswith(".pdf"):
            if not content.lstrip().startswith(b"%PDF-"):
                raise ValueError("Invalid PDF file signature.")
        elif lower_name.endswith((".txt", ".md", ".csv")):
            if b"\x00" in content[:4096]:
                raise ValueError("Binary bytes detected in plain-text document upload.")
        else:
            raise ValueError("Unsupported document format. Allowed: PDF, TXT, MD, CSV.")
