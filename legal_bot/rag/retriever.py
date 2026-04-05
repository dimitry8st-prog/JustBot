from __future__ import annotations

import os
from typing import Any

from db.chroma_store import get_chroma_collection

try:
    from config import CHROMA_COLLECTION, CHROMA_PATH
except ImportError:
    CHROMA_PATH = os.getenv("CHROMA_PATH", "./db/chroma")
    CHROMA_COLLECTION = "npa_norms"


def retrieve_relevant_norms(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    collection = get_chroma_collection(CHROMA_PATH, name=CHROMA_COLLECTION)

    if collection.count() == 0:
        return []

    result = collection.query(query_texts=[query], n_results=top_k)
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]

    items: list[dict[str, Any]] = []
    for i, doc in enumerate(docs):
        meta = metas[i] if i < len(metas) else {}
        items.append({"text": doc, "meta": meta})
    return items
