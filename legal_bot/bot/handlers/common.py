from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.states.appeal_states import AppealStates

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await message.answer(
        "Привет! Я помогу подготовить проект апелляционной жалобы по судебному акту.\n\n"
        "Отправьте PDF судебного решения или определения — я извлеку текст, проанализирую "
        "возможные процессуальные нарушения и сформирую черновик жалобы в DOCX со ссылками на нормы РФ."
    )
    await state.set_state(AppealStates.waiting_for_pdf)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Команды:\n"
        "/start — начать и отправить PDF судебного акта\n"
        "/help — эта справка\n\n"
        "После /start прикрепите один файл в формате PDF (решение или определение суда). "
        "Размер файла ограничен настройками бота. Результат: DOCX с проектом апелляционной жалобы "
        "и краткий отчёт по выявленным нарушениям. Ссылки на нормы ГПК РФ, АПК РФ и др. — в документе."
    )


@router.message(AppealStates.waiting_for_pdf, ~F.document)
async def waiting_for_pdf_hint(message: Message) -> None:
    await message.answer("Ожидаю PDF-файл. Прикрепите документ в формате .pdf")
