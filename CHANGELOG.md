# Changelog

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).

## [0.1.0] — 2026-04-05

### Добавлено

- Безопасные временные файлы: `utils.SecureTempFile`, параметры `AUTO_DELETE_TEMP_FILES`, `TEMP_RETENTION_MINUTES`, документ `SECURITY.md`.
- JSON-логи с маскированием ПДн (`utils/logger.py`), retry с backoff для GigaChat (`utils/retry.py`).
- HTTP health на порту `HEALTH_PORT` (по умолчанию 8080): `bot/health.py`, Docker `HEALTHCHECK`.
- `pyproject.toml` как единый источник зависимостей; extras: `[dev]`, `[ocr]` (PaddleOCR), `[rag]` (ChromaDB + LangChain).
- Пакет генерации DOCX переименован в `docxgen` (устранён конфликт с `python-docx`).
- Ленивый импорт ChromaDB в `db/chroma_store.py`; ленивая инициализация PaddleOCR в `ocr/parser.py`.
- Docker multi-stage, `docker-compose.yml` в корне репозитория, `.dockerignore`.
- Pytest, Ruff, Mypy (strict), GitHub Actions CI (`.github/workflows/ci.yml`).
- Шаблоны: `templates/complaint.jinja`, `templates/example_complaint.docx`, скрипт `scripts/generate_example_complaint.py`.
- Документация: `TROUBLESHOOTING.md`, обновлённый корневой `README.md`, `.cursorrules`.

### Изменено

- Точка входа: `bot/main.py` — JSON-логирование, предупреждение при заданном `POSTGRES_URL` без реализации БД, запуск health-сервера.
- Обработка PDF: загрузка во временный файл через `SecureTempFile`.
