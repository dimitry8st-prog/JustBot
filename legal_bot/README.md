# LegalBot (каталог `legal_bot`)

Полная документация, Docker, безопасность и сценарии — в [корневом README](../README.md).

## Установка зависимостей

Источник истины — `pyproject.toml` (файл `requirements.txt` содержит только комментарии-напоминания).

```bash
pip install -e ".[dev,rag,ocr]"   # полный стек
pip install -e ".[dev]"           # только разработка и тесты без RAG/OCR
pip install -e ".[dev,rag]"      # как в CI
```

## Запуск

```bash
python bot/main.py
```

## Шаблоны

- `templates/complaint.jinja` — структура жалобы (Jinja2).  
- `templates/example_complaint.docx` — пример DOCX.  
- `python scripts/generate_example_complaint.py` — пересоздать пример.
