"""
Анализ процессуальных нарушений: RAG (Chroma) + GigaChat либо fallback.

**Fallback (нет GIGACHAT_CREDENTIALS или ошибка API):** эвристики `_fallback_rules`
по ключевым словам в тексте акта (извещение сторон, пропуск срока, заглушка ст. 330 ГПК).
Подробнее см. тесты `tests/test_rag.py` и README.
"""
from __future__ import annotations

import json
import logging
from typing import Any

from gigachat import GigaChat
from utils.retry import retry_with_backoff

from rag.retriever import retrieve_relevant_norms

try:
    from legislation.refs import get_norm_link
except ImportError:
    get_norm_link = None  # type: ignore[assignment]

from config import LEGISLATION_LINKS_ENABLED

logger = logging.getLogger(__name__)


@retry_with_backoff(
    max_retries=3,
    backoff_factor=2.0,
    retry_on=(429, 500, 502, 503, ConnectionError, TimeoutError, OSError),
)
def _gigachat_chat(giga: Any, prompt: str) -> Any:
    """Один запрос к GigaChat с повторными попытками при сетевых ошибках и 429/5xx."""
    return giga.chat(prompt)


def _build_prompt(text: str, norms: list[dict[str, Any]]) -> str:
    norms_block = "\n".join(
        f"- {item.get('meta', {}).get('article', 'Норма')}: {item.get('text', '')[:800]}"
        for item in norms
    )

    return (
        "Ты юридический ассистент. Найди процессуальные нарушения в судебном акте.\n"
        "Верни строго JSON-массив объектов формата: "
        "[{\"rule\":\"...\",\"violation\":\"...\",\"confidence\":0.0}]\n\n"
        f"Релевантные нормы:\n{norms_block}\n\n"
        f"Текст акта:\n{text[:12000]}"
    )


def analyze_violations(text: str) -> list[dict[str, Any]]:
    """
    Синхронный анализ нарушений: RAG (релевантные нормы) + GigaChat либо fallback.

    Returns:
        Список словарей с полями ``rule``, ``violation``, ``confidence``; при включённых
        ссылках — ``norm_link``.
    """
    from config import GIGACHAT_CREDENTIALS, GIGACHAT_SCOPE, GIGACHAT_VERIFY_SSL, RAG_TOP_K

    norms = retrieve_relevant_norms(text, top_k=RAG_TOP_K)
    credentials = GIGACHAT_CREDENTIALS
    scope = GIGACHAT_SCOPE

    if not credentials:
        logger.warning("GIGACHAT_CREDENTIALS не задан, используем fallback-правила")
        return _enrich_with_links(_fallback_rules(text))

    try:
        prompt = _build_prompt(text, norms)
        with GigaChat(credentials=credentials, scope=scope, verify_ssl_certs=GIGACHAT_VERIFY_SSL) as giga:
            response = _gigachat_chat(giga, prompt)
            content = response.choices[0].message.content

        try:
            data = json.loads(content)
            if isinstance(data, list):
                return _enrich_with_links(data)
        except Exception:
            logger.warning("Ответ LLM не JSON, используем fallback")

        return _enrich_with_links(_fallback_rules(text))
    except Exception as exc:
        logger.exception("Ошибка анализа через GigaChat: %s", exc)
        return _enrich_with_links(_fallback_rules(text))


def _enrich_with_links(violations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Добавляет в каждое нарушение ссылку на норму (законодательство РФ)."""
    if not LEGISLATION_LINKS_ENABLED or get_norm_link is None:
        return violations
    for v in violations:
        rule = v.get("rule") or ""
        if get_norm_link is not None:
            link = get_norm_link(rule, prefer="consultant")
            if link:
                v["norm_link"] = link
    return violations


def _fallback_rules(text: str) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    low = text.lower()

    if "извещ" not in low:
        checks.append({"rule": "ГПК РФ ст. 113", "violation": "Нет явного упоминания извещения сторон", "confidence": 0.45})
    if "срок" in low and "пропущ" in low:
        checks.append({"rule": "ГПК РФ ст. 112", "violation": "Упоминается пропуск процессуального срока", "confidence": 0.52})
    if not checks:
        checks.append({"rule": "ГПК РФ ст. 330", "violation": "Требуется дополнительная проверка оснований отмены", "confidence": 0.30})

    return checks
