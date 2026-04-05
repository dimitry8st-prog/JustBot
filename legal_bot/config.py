"""
Централизованная конфигурация приложения.
Все настройки читаются из переменных окружения с разумными значениями по умолчанию.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _env(key: str, default: str | None = None) -> str | None:
    return os.getenv(key, default)


def _env_int(key: str, default: int) -> int:
    v = os.getenv(key)
    if v is None:
        return default
    try:
        return int(v)
    except ValueError:
        return default


def _env_bool(key: str, default: bool = False) -> bool:
    v = os.getenv(key, "").strip().lower()
    if v in ("1", "true", "yes", "on"):
        return True
    if v in ("0", "false", "no", "off"):
        return False
    return default


# --- Bot ---
BOT_TOKEN: str | None = _env("BOT_TOKEN")
LOG_LEVEL: str = (os.getenv("LOG_LEVEL") or "INFO").strip().upper()
# Лимит размера загружаемого PDF (байты). По умолчанию 20 МБ (Telegram limit 50 MB для бота)
MAX_PDF_SIZE_BYTES: int = _env_int("MAX_PDF_SIZE_BYTES", 20 * 1024 * 1024)
# Таймаут обработки одного документа (секунды)
PROCESSING_TIMEOUT_SEC: int = _env_int("PROCESSING_TIMEOUT_SEC", 300)

# --- GigaChat ---
GIGACHAT_CREDENTIALS: str | None = _env("GIGACHAT_CREDENTIALS")
GIGACHAT_SCOPE: str = (os.getenv("GIGACHAT_SCOPE") or "GIGACHAT_API_PERS").strip()
GIGACHAT_VERIFY_SSL: bool = _env_bool("GIGACHAT_VERIFY_SSL", False)

# --- RAG / ChromaDB ---
CHROMA_PATH: str = (os.getenv("CHROMA_PATH") or "./db/chroma").strip()
CHROMA_COLLECTION: str = (os.getenv("CHROMA_COLLECTION") or "npa_norms").strip()
RAG_TOP_K: int = _env_int("RAG_TOP_K", 8)

# --- Шаблоны и пути ---
BASE_DIR: Path = Path(__file__).resolve().parent
DOCX_TEMPLATE: str = (os.getenv("DOCX_TEMPLATE") or "templates/appeal_template.docx").strip()
TEMPLATES_DIR: Path = BASE_DIR / "templates"
# Каталог для временных файлов (если не задан — системный temp)
TEMP_DIR: str | None = _env("TEMP_DIR")
# Автоудаление временных файлов при выходе из контекста (152-ФЗ; рекомендуется true)
AUTO_DELETE_TEMP_FILES: bool = _env_bool("AUTO_DELETE_TEMP_FILES", True)
# Подсказка для политики хранения (минуты); при AUTO_DELETE_TEMP_FILES=true не используется рантаймом
TEMP_RETENTION_MINUTES: int = _env_int("TEMP_RETENTION_MINUTES", 30)

# --- БД (опционально для логов/метрик) ---
# В текущей версии приложения не подключена: при непустом значении пишется предупреждение в лог.
POSTGRES_URL: str | None = _env("POSTGRES_URL")

# Версия приложения (для логов / health)
APP_VERSION: str = (os.getenv("APP_VERSION") or "0.1.0").strip()

# JSON-логи в файл с ротацией (пусто — только stdout)
LOG_JSON_PATH: str | None = _env("LOG_JSON_PATH")

# Порт HTTP health (Docker HEALTHCHECK)
HEALTH_PORT: int = _env_int("HEALTH_PORT", 8080)

# --- Законодательство ---
# Включить в вывод ссылки на официальные источники (КонсультантПлюс, pravo.gov.ru)
LEGISLATION_LINKS_ENABLED: bool = _env_bool("LEGISLATION_LINKS_ENABLED", True)
