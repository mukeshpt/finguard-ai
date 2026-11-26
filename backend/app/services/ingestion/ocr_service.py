import io
import re
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageOps

from app.core.config import get_settings
from app.services.ingestion.sanitizer import sanitize_untrusted_text


_OCR_ENGINE = None


def _get_rapidocr_engine():
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        from rapidocr import RapidOCR
        _OCR_ENGINE = RapidOCR()
    return _OCR_ENGINE


def extract_text_from_image(image_bytes: bytes, filename: str = "upload.png") -> Tuple[str, Dict[str, Any]]:
    """
    Extract text from screenshots, social posts, and financial ads using local RapidOCR + Pillow preprocessing.
    Also inspects visual chart heuristics (e.g. potential truncated Y-axis or chart keywords) and records OCR confidence.
    """
    try:
        img = Image.open(io.BytesIO(image_bytes))
        img = ImageOps.exif_transpose(img).convert("RGB")
    except Exception as exc:
        raise ValueError("Unable to decode uploaded image file.") from exc

    width, height = img.size
    # Upscale small screenshots for better OCR accuracy on financial numerals
    if max(width, height) < 900:
        scale = 2
        img_for_ocr = img.resize((width * scale, height * scale), Image.Resampling.BICUBIC)
    else:
        img_for_ocr = img

    img_array = np.array(img_for_ocr)
    ocr_lines: List[str] = []
    confidences: List[float] = []
    engine_used = "rapidocr_local"

    try:
        engine = _get_rapidocr_engine()
        result = engine(img_array)
        # RapidOCR v3 returns RapidOCROutput with .txts and .scores; v1/v2 returns list tuples
        if hasattr(result, "txts") and result.txts:
            ocr_lines = [str(t).strip() for t in result.txts if str(t).strip()]
            if hasattr(result, "scores") and result.scores is not None:
                confidences = [float(s) for s in result.scores]
        elif isinstance(result, tuple) and result[0]:
            for item in result[0]:
                if len(item) >= 2:
                    ocr_lines.append(str(item[1]).strip())
                    if len(item) >= 3:
                        confidences.append(float(item[2]))
    except Exception as exc:
        raise RuntimeError(f"Local OCR engine encountered an error: {exc}") from exc

    extracted_raw = "\n".join(ocr_lines).strip()

    # Optional Gemini multimodal enhancement if local OCR got very sparse text and Gemini key is configured
    settings = get_settings()
    if len(extracted_raw) < 12 and settings.gemini_api_key.strip():
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.gemini_api_key)
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                    "Transcribe all text, numbers, percentages, chart axis labels, and disclaimers visible in this financial image verbatim.",
                ],
            )
            if response.text and len(response.text.strip()) > len(extracted_raw):
                extracted_raw = response.text.strip()
                engine_used = f"gemini_vision ({settings.gemini_model})"
        except Exception:
            pass

    cleaned, warnings = sanitize_untrusted_text(extracted_raw)
    if len(cleaned) < 5:
        raise ValueError(
            "No readable financial text was detected in the uploaded image. Please upload a clearer, higher-resolution screenshot."
        )

    visual_notes = _detect_chart_or_ad_heuristics(cleaned, width, height)
    avg_conf = round(sum(confidences) / len(confidences), 3) if confidences else None

    return cleaned, {
        "input_channel": "image_ocr",
        "filename": filename,
        "image_dimensions": f"{width}x{height}",
        "ocr_engine": engine_used,
        "ocr_line_count": len(ocr_lines),
        "ocr_avg_confidence": avg_conf,
        "visual_chart_warnings": visual_notes,
        "sanitization_warnings": warnings,
    }


def _detect_chart_or_ad_heuristics(ocr_text: str, width: int, height: int) -> List[str]:
    notes: List[str] = []
    lower = ocr_text.lower()
    # Look for numeric axis ticks that do not include 0 alongside chart/growth terms
    axis_nums = [float(m) for m in re.findall(r"(?<!\d)(\d{2,4}(?:\.\d+)?)(?!%)", ocr_text) if float(m) < 10000]
    has_zero = bool(re.search(r"(?<!\d)0(?:\.0+)?(?!\d)", ocr_text))
    if len(axis_nums) >= 4 and not has_zero and any(
        kw in lower for kw in ("chart", "growth", "index", "nifty", "sensex", "return", "vs", "year", "q1", "q2")
    ):
        min_tick, max_tick = min(axis_nums), max(axis_nums)
        span = max(max_tick - min_tick, 1e-3)
        exaggeration = round(max_tick / span, 1) if max_tick > min_tick else 1.0
        notes.append(
            f"Numeric axis labels extracted from image ({min_tick:g}–{max_tick:g}) omit a 0 baseline — "
            f"a truncated Y-axis can visually exaggerate slope/bar-height differences by ~{exaggeration}x."
        )
    if any(kw in lower for kw in ("sponsored", "ad ", "promoted", "whatsapp", "telegram", "join free")):
        notes.append(
            "Promotional/social forwarding markers detected in screenshot text; treat claims as unverified advertising until corroborated."
        )
    return notes
