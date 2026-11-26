import re
from typing import Any, Dict, Optional, Tuple
from urllib.parse import parse_qs, urlparse

import httpx
from bs4 import BeautifulSoup

from app.core.config import get_settings
from app.services.ingestion.sanitizer import sanitize_untrusted_text, validate_public_url


YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtu.be"}


def extract_youtube_video_id(url: str) -> Optional[str]:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in YOUTUBE_HOSTS:
        return None
    if "youtu.be" in host:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid or None
    if parsed.path.startswith("/watch"):
        return parse_qs(parsed.query).get("v", [None])[0]
    if parsed.path.startswith(("/shorts/", "/embed/", "/live/")):
        parts = [p for p in parsed.path.split("/") if p]
        return parts[1] if len(parts) >= 2 else None
    return None


def extract_video_transcript(url: str) -> Tuple[str, Dict[str, Any]]:
    """Extract accessible transcript from a YouTube URL using youtube-transcript-api."""
    safe_url = validate_public_url(url)
    video_id = extract_youtube_video_id(safe_url)
    if not video_id:
        raise ValueError(
            "Currently only public YouTube video URLs with accessible captions/transcripts are supported for video extraction."
        )

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError as exc:
        raise RuntimeError("youtube-transcript-api package is not installed.") from exc

    try:
        api = YouTubeTranscriptApi()
        transcript_segments = api.fetch(video_id, languages=["en", "en-IN", "hi"])
        text_parts = [getattr(seg, "text", None) or seg.get("text", "") for seg in transcript_segments]
        raw_transcript = " ".join(p.strip() for p in text_parts if p and p.strip())
    except Exception as exc:
        raise ValueError(
            f"Could not retrieve an accessible transcript for video '{video_id}'. "
            f"The video may have captions disabled, be private, or live network access may be restricted ({type(exc).__name__})."
        ) from exc

    cleaned, warnings = sanitize_untrusted_text(raw_transcript)
    if len(cleaned) < 20:
        raise ValueError("Retrieved video transcript was empty or too short for financial claim analysis.")

    return cleaned[:15000], {
        "input_channel": "video_transcript",
        "video_id": video_id,
        "source_url": safe_url,
        "char_count": len(cleaned),
        "sanitization_warnings": warnings,
    }


def extract_url_content(url: str) -> Tuple[str, Dict[str, Any]]:
    """Fetch and parse clean financial article text, title, publisher, and publish date from a public URL."""
    settings = get_settings()
    safe_url = validate_public_url(url)
    if not settings.allow_outbound_url_fetch:
        raise ValueError("Outbound URL fetching is disabled by server configuration.")

    # Auto-route YouTube URLs to transcript pipeline
    if extract_youtube_video_id(safe_url):
        return extract_video_transcript(safe_url)

    headers = {
        "User-Agent": "FinGuardAI-Verifier/1.0 (+https://finguard.local; research-verification)",
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9",
    }
    try:
        with httpx.Client(timeout=12.0, follow_redirects=True, max_redirects=4) as client:
            resp = client.get(safe_url, headers=headers)
            resp.raise_for_status()
            final_url = validate_public_url(str(resp.url))
            content_type = resp.headers.get("content-type", "").lower()
            raw_body = resp.text[:500_000]
    except httpx.HTTPError as exc:
        raise ValueError(
            f"Unable to fetch URL '{safe_url}'. Target site may be blocking automated requests or network access is unavailable ({type(exc).__name__})."
        ) from exc

    if "text/plain" in content_type:
        cleaned, warnings = sanitize_untrusted_text(raw_body)
        return cleaned[:15000], {
            "input_channel": "url",
            "source_url": final_url,
            "page_title": urlparse(final_url).hostname or "External Text",
            "published_date": None,
            "publisher": urlparse(final_url).hostname,
            "sanitization_warnings": warnings,
        }

    soup = BeautifulSoup(raw_body, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "aside", "form"]):
        tag.decompose()

    title = None
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()
    elif soup.title and soup.title.string:
        title = soup.title.string.strip()

    pub_date = None
    for attr_name, attr_val in [
        ("property", "article:published_time"),
        ("name", "pubdate"),
        ("name", "publish-date"),
        ("name", "date"),
        ("itemprop", "datePublished"),
    ]:
        meta = soup.find("meta", attrs={attr_name: attr_val})
        if meta and meta.get("content"):
            pub_date = meta["content"].strip()
            break
    if not pub_date:
        time_tag = soup.find("time")
        if time_tag:
            pub_date = (time_tag.get("datetime") or time_tag.get_text(" ", strip=True) or "").strip() or None

    publisher = None
    site_name = soup.find("meta", property="og:site_name")
    if site_name and site_name.get("content"):
        publisher = site_name["content"].strip()
    if not publisher:
        publisher = urlparse(final_url).hostname

    article_node = soup.find("article") or soup.find("main") or soup.body or soup
    paragraphs = [
        p.get_text(" ", strip=True)
        for p in article_node.find_all(["h1", "h2", "h3", "p", "li"])
        if len(p.get_text(" ", strip=True)) > 20
    ]
    extracted_raw = "\n".join(paragraphs) if paragraphs else soup.get_text(" ", strip=True)
    extracted_raw = re.sub(r"\s{2,}", " ", extracted_raw)

    cleaned, warnings = sanitize_untrusted_text(extracted_raw)
    if len(cleaned) < 25:
        raise ValueError(
            "Fetched page did not contain enough readable text (it may require JavaScript rendering or authentication)."
        )

    return cleaned[:15000], {
        "input_channel": "url",
        "source_url": final_url,
        "page_title": title or publisher or "Extracted Web Page",
        "published_date": pub_date,
        "publisher": publisher,
        "char_count": len(cleaned),
        "sanitization_warnings": warnings,
    }
