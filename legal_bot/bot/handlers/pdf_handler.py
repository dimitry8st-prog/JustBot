from __future__ import annotations

import asyncio
import logging
import os
from typing import Any

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile, Message
from docxgen.generator import generate_appeal_docx
from ocr.parser import parse_pdf_to_json
from rag.analyzer import analyze_violations
from utils.file_manager import SecureTempFile

from bot.states.appeal_states import AppealStates

try:
    from config import MAX_PDF_SIZE_BYTES, PROCESSING_TIMEOUT_SEC
except ImportError:
    MAX_PDF_SIZE_BYTES = 20 * 1024 * 1024
    PROCESSING_TIMEOUT_SEC = 300

logger = logging.getLogger(__name__)
router = Router()


def _run_processing(temp_pdf_path: str) -> tuple[dict[str, Any], list[dict[str, Any]], str | None]:
    """Синхронная обработка в отдельном потоке; возвращает (case_data, violations, doc_path)."""
    case_data = parse_pdf_to_json(temp_pdf_path)
    violations = analyze_violations(case_data.get("text", ""))
    doc_path = generate_appeal_docx(case_data, violations)
    return case_data, violations, doc_path


@router.message(AppealStates.waiting_for_pdf, F.document.mime_type == "application/pdf")
async def process_pdf(message: Message, state: FSMContext) -> None:
    doc_path: str | None = None
    case_data: dict[str, Any] = {}
    violations: list[dict[str, Any]] = []
    processed_ok = False

    try:
        bot = message.bot
        document = message.document
        if bot is None or document is None:
            await message.answer("Не удалось получить файл.")
            return
        file = await bot.get_file(document.file_id)
        file_path = file.file_path
        if not file_path:
            await message.answer("Не удалось получить путь к файлу в Telegram.")
            return
        if file.file_size and file.file_size > MAX_PDF_SIZE_BYTES:
            await message.answer(
                f"Файл слишком большой. Максимальный размер: {MAX_PDF_SIZE_BYTES // (1024*1024)} МБ."
            )
            return

        await message.answer(
            "Файл получен. Извлекаю текст и анализирую нарушения — это может занять несколько минут."
        )

        stream = await bot.download_file(file_path)
        if stream is None:
            await message.answer("Не удалось скачать файл.")
            return
        data = stream.read()
        if len(data) > MAX_PDF_SIZE_BYTES:
            await message.answer(
                f"Файл слишком большой. Максимальный размер: {MAX_PDF_SIZE_BYTES // (1024*1024)} МБ."
            )
            return

        loop = asyncio.get_event_loop()
        with SecureTempFile(suffix=".pdf", prefix="in_") as tmp_pdf:
            tmp_pdf.write(data)
            tmp_pdf.flush()
            tmp_pdf.close()
            temp_pdf_path = tmp_pdf.path
            case_data, violations, doc_path = await asyncio.wait_for(
                loop.run_in_executor(None, lambda: _run_processing(temp_pdf_path)),
                timeout=float(PROCESSING_TIMEOUT_SEC),
            )
            processed_ok = True

        if processed_ok:
            if doc_path and os.path.exists(doc_path):
                await message.answer_document(
                    FSInputFile(doc_path),
                    caption="Готово: проект апелляционной жалобы",
                )
            await message.answer(
                f"Дело: {case_data.get('case') or 'не найдено'}\n"
                f"Суд: {case_data.get('court') or 'не найден'}\n"
                f"Найдено возможных нарушений: {len(violations)}"
            )

    except TimeoutError:
        logger.warning("Таймаут обработки PDF (user_id=%s)", message.from_user.id if message.from_user else None)
        await message.answer(
            "Обработка заняла слишком много времени. Уменьшите объём документа или попробуйте позже."
        )
    except Exception as exc:
        logger.exception("Ошибка обработки PDF: %s", exc)
        await message.answer("Произошла ошибка при обработке PDF. Попробуйте еще раз.")

    finally:
        if doc_path and os.path.exists(doc_path):
            os.unlink(doc_path)
        await state.set_state(AppealStates.waiting_for_pdf)
