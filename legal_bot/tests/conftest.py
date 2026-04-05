"""Общие фикстуры: стабы Chroma, aiogram."""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest


class _FakeChromaCollection:
    """In-memory заглушка коллекции ChromaDB."""

    def count(self) -> int:
        return 0

    def query(self, **_kwargs: object) -> dict:
        return {"documents": [[]], "metadatas": [[]]}


def _fake_get_chroma_collection(*_a: object, **_k: object) -> _FakeChromaCollection:
    return _FakeChromaCollection()


@pytest.fixture(autouse=True)
def _patch_chroma(monkeypatch: pytest.MonkeyPatch) -> None:
    """RAG и health используют get_chroma_collection; retriever держит старый импорт — патчим оба."""
    monkeypatch.setattr("db.chroma_store.get_chroma_collection", _fake_get_chroma_collection)
    monkeypatch.setattr("rag.retriever.get_chroma_collection", _fake_get_chroma_collection)


@pytest.fixture
def mock_bot() -> MagicMock:
    """Минимальный Mock Telegram-бота aiogram."""
    bot = MagicMock()
    bot.get_file = AsyncMock()
    bot.download_file = AsyncMock()
    return bot
