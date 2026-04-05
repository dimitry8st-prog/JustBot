from __future__ import annotations

import config as app_config
import pytest
from rag import analyzer


def test_fallback_rules_detects_missing_notice() -> None:
    # Без подстроки «извещ» — эвристика ГПК ст. 113
    text = "решение суда по делу постановлено в отсутствие сторон"
    items = analyzer._fallback_rules(text)
    assert any("113" in (i.get("rule") or "") for i in items)


def test_analyze_violations_without_gigachat(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(app_config, "GIGACHAT_CREDENTIALS", None)
    out = analyzer.analyze_violations("текст суда без извещения сторон")
    assert isinstance(out, list)
    assert len(out) >= 1
