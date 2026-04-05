from __future__ import annotations

from pathlib import Path

import ocr.parser as parser_mod
import pytest


def test_parse_pdf_to_json_uses_text_stub(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    pdf = tmp_path / "f.pdf"
    pdf.write_bytes(b"%PDF-1.4 fake")

    monkeypatch.setattr(
        parser_mod,
        "_extract_text_pymupdf",
        lambda _p: "x" * 500 + "\nдело № 1-100/2024\nРайонный суд г. Москвы\nИстец: Иванов",
    )

    data = parser_mod.parse_pdf_to_json(str(pdf))
    assert "дело" in (data.get("case") or "").lower() or "1-100" in (data.get("case") or "")
    assert len(data.get("text", "")) >= 400
