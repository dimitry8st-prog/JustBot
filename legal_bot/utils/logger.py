"""JSON-логирование с ротацией и маскированием ПДн."""
from __future__ import annotations

import json
import logging
import logging.handlers
import re
import sys
from collections.abc import MutableMapping
from datetime import UTC, datetime
from typing import Any

LOG_JSON_PATH: str | None
LOG_LEVEL: str
try:
    from config import LOG_JSON_PATH as _LJP
    from config import LOG_LEVEL as _LL
except ImportError:
    LOG_JSON_PATH = None
    LOG_LEVEL = "INFO"
else:
    LOG_JSON_PATH = _LJP
    LOG_LEVEL = _LL


# Паспорт РФ, телефоны, типовые маркеры адреса; ФИО — эвристика «3 слова с заглавных»
_RE_PASSPORT = re.compile(r"\b\d{4}\s?\d{6}\b")
_RE_PHONE = re.compile(
    r"(?:\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}\b",
    re.IGNORECASE,
)
_RE_ADDRESS = re.compile(
    r"\b(ул\.?|улица|просп\.?|пр-т|д\.|дом|кв\.?|квартира)\s*[№]?\s*[\w\d\-/]+",
    re.IGNORECASE,
)
_RE_FIO = re.compile(
    r"\b[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\b",
)


def mask_pii(text: str) -> str:
    """Маскирует типовые ПДн в строке сообщения."""
    if not text:
        return text
    s = _RE_PASSPORT.sub("[ПАСПОРТ]", text)
    s = _RE_PHONE.sub("[ТЕЛЕФОН]", s)
    s = _RE_ADDRESS.sub("[АДРЕС]", s)
    s = _RE_FIO.sub("[ФИО]", s)
    return s


class PIIMaskingFilter(logging.Filter):
    """Фильтр: маскирует ПДн в тексте записи до сериализации."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = mask_pii(record.msg)
        if record.args:
            new_args: list[Any] = []
            for a in record.args:
                if isinstance(a, str):
                    new_args.append(mask_pii(a))
                else:
                    new_args.append(a)
            record.args = tuple(new_args)
        return True


class JsonFormatter(logging.Formatter):
    """Форматер записи лога в одну строку JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: MutableMapping[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": mask_pii(record.getMessage()),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def setup_logging() -> None:
    """Настраивает корневой логгер: JSON в stdout и опционально ротируемый файл."""
    level = getattr(logging, str(LOG_LEVEL).upper(), logging.INFO)
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level)

    pii_filter = PIIMaskingFilter()
    fmt = JsonFormatter()

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(fmt)
    stream_handler.addFilter(pii_filter)
    root.addHandler(stream_handler)

    if LOG_JSON_PATH:
        file_handler = logging.handlers.RotatingFileHandler(
            LOG_JSON_PATH,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setFormatter(fmt)
        file_handler.addFilter(pii_filter)
        root.addHandler(file_handler)
