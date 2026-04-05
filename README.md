# Юридический бот (LegalBot)

Telegram-бот для анализа судебных актов: извлечение текста из PDF (OCR при необходимости) → выявление процессуальных нарушений (RAG + LLM) → генерация проекта апелляционной жалобы в DOCX **со ссылками на законодательство РФ**.

Подходит для подготовки апелляционных жалоб по гражданским, арбитражным и административным делам с опорой на ГПК РФ, АПК РФ, КАС РФ и другие акты.

---

## Требования к ОС и Python

- **Python:** 3.11+ (рекомендуется 3.11; в Docker используется 3.11-slim).
- **ОС:** Linux (в т.ч. WSL) или Docker — для полного стека с ChromaDB и PaddleOCR. На Windows без Docker можно ставить `pip install -e ".[dev]"` и гонять тесты; для RAG/OCR в проде предпочтительны Linux или образ из `legal_bot/Dockerfile`.
- **Сеть:** Telegram API; опционально GigaChat.

---

## Возможности

- **Загрузка PDF** судебного решения или определения.
- **Извлечение текста:** PyMuPDF для цифровых PDF; PaddleOCR для сканов (extra `[ocr]`).
- **Анализ нарушений:** RAG по ChromaDB (extra `[rag]`) + GigaChat; без API — **fallback** (см. ниже).
- **Ссылки на законодательство РФ** в отчёт и DOCX (`LEGISLATION_LINKS_ENABLED`).
- **HTTP health:** `GET /health` на порту `HEALTH_PORT` (по умолчанию 8080) для Docker/Kubernetes.
- **Временные файлы:** `SecureTempFile` с автоудалением (152-ФЗ), см. [SECURITY.md](SECURITY.md).

---

## Fallback-логика (без GigaChat)

Если `GIGACHAT_CREDENTIALS` не задан или API вернул непарсибельный ответ / ошибку после retry, используется модуль `rag.analyzer._fallback_rules`: эвристики по тексту акта (наличие подстроки «извещ», упоминание пропуска срока, иначе заглушка по ст. 330 ГПК РФ). Поведение задокументировано в docstring модуля `rag.analyzer` и покрыто тестами `tests/test_rag.py`.

---

## Законодательство РФ

| Акт | Источники |
|-----|-----------|
| ГПК РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_39570/), [pravo.gov.ru](http://pravo.gov.ru) |
| АПК РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_37800/) |
| УПК РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_34481/) |
| КАС РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_16562/) |
| ГК РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_5142/) |
| КоАП РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_34661/) |
| УК РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_10699/) |
| Конституция РФ | [КонсультантПлюс](https://www.consultant.ru/document/cons_doc_LAW_28399/) |

---

## Стек

- **Bot:** aiogram 3  
- **PDF:** PyMuPDF, PaddleOCR (optional extra `[ocr]`)  
- **RAG:** ChromaDB, LangChain (optional extra `[rag]`)  
- **LLM:** GigaChat (optional)  
- **DOCX:** python-docx; шаблоны Jinja2 в `legal_bot/templates/`  
- **Конфиг:** `config.py`, `python-dotenv`  
- **Observability:** JSON-логи (`utils/logger.py`), retry (`utils/retry.py`)

---

## Структура проекта

```text
Юридический бот/
├── .cursorrules
├── .github/workflows/ci.yml
├── CHANGELOG.md
├── TROUBLESHOOTING.md
├── SECURITY.md
├── docker-compose.yml
├── README.md
└── legal_bot/
    ├── bot/                 # aiogram, health HTTP
    ├── ocr/
    ├── rag/
    ├── docxgen/             # генерация DOCX (не путать с пакетом python-docx)
    ├── db/                  # Chroma (ленивый импорт)
    ├── legislation/
    ├── utils/               # SecureTempFile, logger, retry
    ├── templates/         # complaint.jinja, example_complaint.docx, appeal_template.docx.jinja
    ├── tests/
    ├── scripts/
    ├── pyproject.toml       # зависимости и tooling
    ├── pytest.ini
    ├── Dockerfile
    ├── config.py
    └── .env.example
```

---

## Пример шаблона

- Текстовая структура жалобы: `legal_bot/templates/complaint.jinja`.
- Пример готового DOCX: `legal_bot/templates/example_complaint.docx` (пересборка: из каталога `legal_bot` выполнить `python scripts/generate_example_complaint.py`).

---

## Быстрый старт (локально)

```bash
cd legal_bot
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev,rag,ocr]"
cp .env.example .env
# Укажите BOT_TOKEN; опционально GIGACHAT_CREDENTIALS
python scripts/seed_norms.py
python bot/main.py
```

Минимальная установка для разработки без сборки Chroma на Windows: `pip install -e ".[dev]"` (тесты подменяют Chroma).

---

## Docker

Из **корня** репозитория:

```bash
cp legal_bot/.env.example legal_bot/.env
# Заполните legal_bot/.env
docker compose up --build
```

Порт **8080** — health. Volume для Chroma: `chroma_data`.

---

## Тестирование и качество кода

Из каталога `legal_bot`:

```bash
pip install -e ".[dev,rag]"
python -m ruff check bot config.py utils ocr rag docxgen db legislation tests
python -m mypy
python -m pytest
```

CI: GitHub Actions (`.github/workflows/ci.yml`) — Ruff, Mypy, Pytest с порогом покрытия.

---

## Конфигурация (переменные окружения)

Ключевые параметры см. в `legal_bot/.env.example`. Дополнительно:

| Переменная | Описание |
|------------|----------|
| `AUTO_DELETE_TEMP_FILES` | Удалять временные файлы в `SecureTempFile` (по умолчанию `true`) |
| `TEMP_RETENTION_MINUTES` | Подсказка политики хранения (документация) |
| `LOG_JSON_PATH` | Файл JSON-логов с ротацией (пусто = только stdout) |
| `HEALTH_PORT` | Порт HTTP `/health` |
| `APP_VERSION` | Версия в логах и health |
| `POSTGRES_URL` | Зарезервировано; в текущей версии **не используется** — при непустом значении в лог пишется предупреждение |

---

## Troubleshooting и история изменений

- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)  
- [CHANGELOG.md](CHANGELOG.md)  
- [SECURITY.md](SECURITY.md)

---

## Сценарий работы

1. Пользователь отправляет PDF.  
2. Файл сохраняется во временный каталог через `SecureTempFile`, после обработки удаляется.  
3. Парсер извлекает текст и эвристики (дело, суд, участники).  
4. RAG подбирает нормы из ChromaDB (если установлен extra `[rag]` и база заполнена).  
5. GigaChat или fallback формирует список нарушений; при необходимости добавляются ссылки на НПА.  
6. Генерируется DOCX (`docxgen.generator`), отправляется пользователю; файл результата удаляется после отправки.

---

## Лицензия и ответственность

Результаты работы бота носят справочный характер и не заменяют консультацию юриста. Официальные тексты актов: [pravo.gov.ru](http://pravo.gov.ru), [consultant.ru](https://www.consultant.ru).
