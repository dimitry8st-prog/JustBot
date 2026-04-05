from __future__ import annotations

import io
import logging
import re
from typing import Any

import fitz  # PyMuPDF
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

_ocr_engine: Any | None = None


def _get_ocr_engine() -> Any:
    """
    Ленивая инициализация PaddleOCR.

    Установка: ``pip install '.[ocr]'`` (см. pyproject.toml). Без пакета OCR-ветка недоступна.
    """
    global _ocr_engine
    if _ocr_engine is None:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError(
                "PaddleOCR не установлен. Выполните: pip install '.[ocr]' "
                "(или используйте Docker-образ, где extra [ocr] включён)."
            ) from exc
        _ocr_engine = PaddleOCR(use_angle_cls=True, lang="ru", use_gpu=False)
    return _ocr_engine


def _extract_text_pymupdf(pdf_path: str) -> str:
    """Извлекает текст из «цифрового» PDF через PyMuPDF."""
    doc = fitz.open(pdf_path)
    try:
        chunks: list[str] = []
        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)
            chunks.append(page.get_text("text"))
        return "\n".join(chunks).strip()
    finally:
        doc.close()


def _extract_text_ocr(pdf_path: str) -> str:
    """Резервное OCR для отсканированных страниц."""
    ocr = _get_ocr_engine()
    doc = fitz.open(pdf_path)
    try:
        page_chunks: list[str] = []
        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)
            pix = page.get_pixmap(dpi=220)
            img_bytes = pix.tobytes("png")

            image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            image_array = np.array(image)
            result = ocr.ocr(image_array, cls=True)

            lines: list[str] = []
            for block in result or []:
                for row in block:
                    if row and len(row) > 1 and row[1]:
                        lines.append(str(row[1][0]))

            page_chunks.append("\n".join(lines))

        return "\n".join(page_chunks).strip()
    finally:
        doc.close()


def parse_pdf_to_json(pdf_path: str) -> dict[str, Any]:
    """Извлекает текст судебного акта и эвристики (дело, суд, участники)."""
    text = _extract_text_pymupdf(pdf_path)
    if len(text) < 400:
        try:
            text = _extract_text_ocr(pdf_path)
        except RuntimeError as e:
            logger.warning("ocr_unavailable: %s", e)

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    case_number = ""
    court_name = ""
    parties: list[str] = []

    case_regex = re.compile(r"(дело\s*№\s*[\w\-/]+|№\s*[\w\-/]+)", re.IGNORECASE)

    for line in lines:
        if not case_number:
            match = case_regex.search(line)
            if match:
                case_number = match.group(0)

        if not court_name and "суд" in line.lower():
            court_name = line

        low = line.lower()
        if "истец" in low or "ответчик" in low or "заявитель" in low:
            parties.append(line)

    return {
        "case": case_number,
        "court": court_name,
        "parties": parties,
        "text": text,
    }
