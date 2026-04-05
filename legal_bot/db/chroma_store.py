"""ChromaDB: коллекция норм для RAG (ленивый импорт chromadb — extra ``[rag]``)."""
from __future__ import annotations

import os
from typing import Any


def get_chroma_collection(path: str | None = None, name: str = "npa_norms") -> Any:
    """Возвращает коллекцию Chroma; требует ``pip install '.[rag]'``."""
    try:
        from chromadb import PersistentClient
    except ImportError as exc:
        raise ImportError(
            "Пакет chromadb не установлен. Выполните: pip install '.[rag]' "
            "(или Docker-образ с extra rag)."
        ) from exc

    if path is None:
        try:
            from config import CHROMA_PATH

            path = CHROMA_PATH
        except ImportError:
            path = os.getenv("CHROMA_PATH", "./db/chroma")
    os.makedirs(path, exist_ok=True)
    client = PersistentClient(path=path)
    try:
        return client.get_collection(name)
    except Exception:
        return client.create_collection(name=name)


def upsert_norms(
    collection: Any,
    ids: list[str],
    docs: list[str],
    metadatas: list[dict[str, Any]],
) -> None:
    """Добавляет или обновляет документы в коллекции."""
    collection.upsert(ids=ids, documents=docs, metadatas=metadatas)
