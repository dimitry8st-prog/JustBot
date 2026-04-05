#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генерирует ``templates/example_complaint.docx`` из мок-данных (без LLM).

Запуск из каталога ``legal_bot``::

    python scripts/generate_example_complaint.py
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Pt


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "templates" / "example_complaint.docx"
    out.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    doc.add_heading("Апелляционная жалоба (пример)", level=0)
    p = doc.add_paragraph()
    p.add_run("В ").bold = True
    p.add_run("_________________ суд (апелляционная инстанция)")

    doc.add_paragraph("Через: Районный суд г. Москвы")
    doc.add_paragraph("Истец: Иванов И.И.")
    doc.add_paragraph("Ответчик: ПАО «Пример»")
    doc.add_paragraph("Дело № 2-3847/2024")

    doc.add_heading("Основания (возможные нарушения)", level=1)
    for line in (
        "ГПК РФ ст. 113 — нарушение правил об извещении о времени и месте судебного заседания.",
        "ГПК РФ ст. 330 — несоответствие выводов суда обстоятельствам дела.",
    ):
        para = doc.add_paragraph(line, style="List Bullet")
        for r in para.runs:
            r.font.size = Pt(11)

    doc.add_heading("Прошу", level=1)
    doc.add_paragraph(
        "Отменить решение суда первой инстанции и принять новый судебный акт либо изменить решение."
    )

    doc.save(out)
    print(f"Written {out}")


if __name__ == "__main__":
    main()
