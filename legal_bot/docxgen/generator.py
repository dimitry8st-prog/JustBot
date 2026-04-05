from __future__ import annotations

import os
import tempfile
from datetime import datetime
from typing import Any

from docx import Document
from docx.shared import Pt

try:
    from config import LEGISLATION_LINKS_ENABLED, TEMP_DIR
except ImportError:
    LEGISLATION_LINKS_ENABLED = False
    TEMP_DIR = None


def generate_appeal_docx(case_data: dict[str, Any], violations: list[dict[str, Any]]) -> str:
    """
    Собирает DOCX с проектом апелляционной жалобы.

    Returns:
        Путь к временному файлу; вызывающий код обязан удалить файл после использования (152-ФЗ).
    """
    doc = Document()

    doc.add_heading("Апелляционная жалоба", level=1)
    doc.add_paragraph(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    doc.add_paragraph(f"Номер дела: {case_data.get('case') or 'не найден'}")
    doc.add_paragraph(f"Суд: {case_data.get('court') or 'не найден'}")

    doc.add_heading("Участники", level=2)
    parties = case_data.get("parties") or []
    if parties:
        for party in parties:
            doc.add_paragraph(str(party), style="List Bullet")
    else:
        doc.add_paragraph("Не удалось извлечь участников из документа")

    doc.add_heading("Выявленные возможные нарушения", level=2)
    for item in violations:
        rule = item.get("rule", "Норма")
        violation = item.get("violation", "Описание отсутствует")
        doc.add_paragraph(f"{rule}: {violation}", style="List Bullet")
        if LEGISLATION_LINKS_ENABLED and item.get("norm_link"):
            link_para = doc.add_paragraph()
            run = link_para.add_run(f"Ссылка на норму: {item['norm_link']}")
            run.font.size = Pt(9)
            run.font.italic = True

    doc.add_heading("Исходный фрагмент", level=2)
    text = (case_data.get("text") or "")[:2500]
    doc.add_paragraph(text if text else "Текст не извлечен")

    fd, path = tempfile.mkstemp(prefix="appeal_", suffix=".docx", dir=TEMP_DIR)
    os.close(fd)
    doc.save(path)
    return path
