# Устранение неполадок (LegalBot)

## PaddleOCR / OpenCV падает при старте

**Симптомы:** ошибки импорта `cv2`, `libGL`, сегфолт при первом OCR.

**Решение:** используйте Docker-образ из репозитория (установлены `libgl1`, `libglib2.0-0`, шрифты). На Linux без Docker: `sudo apt install libgl1 libglib2.0-0`. На Windows полную OCR-цепочку проще поднять в WSL или контейнере.

## ChromaDB: блокировка / «database is locked»

**Симптомы:** ошибка при параллельном доступе к каталогу `CHROMA_PATH`.

**Решение:** один процесс бота на коллекцию; не открывайте ту же папку с двух инстансов. В Docker смонтируйте отдельный volume на `/data/chroma`.

## GigaChat: 429 / 5xx

**Симптомы:** временные отказы API.

**Решение:** в коде включены повторные попытки с backoff (`utils/retry.py`). Уменьшите частоту запросов; проверьте квоты и `GIGACHAT_SCOPE`.

## PDF больше лимита (20 МБ по умолчанию)

**Решение:** увеличьте `MAX_PDF_SIZE_BYTES` в `.env` (с учётом лимита Telegram для ботов) или отправьте сжатый PDF.

## UnicodeDecodeError / кракозябры в логах

**Решение:** консоль UTF-8 (`chcp 65001` в Windows), переменная `PYTHONUTF8=1`. Лог-файл задаётся в `LOG_JSON_PATH` с кодировкой UTF-8.

## Не хватает системных библиотек в Docker

**Решение:** образ уже ставит зависимости для Paddle. Если меняете базовый образ, перенесите пакеты из `legal_bot/Dockerfile` (стадия `runtime`).

## `pip install` падает на `chroma-hnswlib` (Windows)

**Решение:** для разработки без RAG: `pip install -e ".[dev]"` (без extra `[rag]`). Тесты подменяют Chroma. Для продакшена используйте Linux/Docker и `pip install -e ".[dev,rag]"` или образ.

## Healthcheck в Docker падает

**Решение:** убедитесь, что порт `8080` проброшен и `HEALTH_PORT` совпадает. Дайте контейнеру время на старт (`start_period` в HEALTHCHECK уже увеличен).

## Модуль `docx` не тот (ImportError Document)

**Решение:** в проекте пакет генерации называется `docxgen`, не `docx`. Импорт из библиотеки: `from docx import Document` (python-docx); из проекта: `from docxgen.generator import generate_appeal_docx`.
