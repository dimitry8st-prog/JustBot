from __future__ import annotations

import os

from docxgen.generator import generate_appeal_docx


def test_generate_appeal_docx_writes_file() -> None:
    case_data = {
        "case": "№ 2-99/2024",
        "court": "Суд",
        "parties": ["Истец: А", "Ответчик: Б"],
        "text": "пример текста",
    }
    violations = [{"rule": "ГПК РФ ст. 330", "violation": "Проверка", "confidence": 0.5}]
    path = generate_appeal_docx(case_data, violations)
    try:
        assert os.path.isfile(path)
        assert os.path.getsize(path) > 500
    finally:
        if os.path.isfile(path):
            os.unlink(path)
