"""
Справочник норм законодательства РФ со ссылками на официальные источники.
Используется для подстановки в тексты жалоб и отчёты анализа.
Источники: КонсультантПлюс (consultant.ru), Официальный интернет-портал правовой информации (pravo.gov.ru).
"""
from __future__ import annotations

import re

# Официальные ссылки на документы (КонсультантПлюс — актуальные редакции)
# Дополнительно: pravo.gov.ru — публикация в Собрании законодательства РФ
LEGISLATION_REFERENCE: dict[str, dict[str, str]] = {
    "ГПК РФ": {
        "name": "Гражданский процессуальный кодекс Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_39570/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108251",
    },
    "АПК РФ": {
        "name": "Арбитражный процессуальный кодекс Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_37800/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108250",
    },
    "УПК РФ": {
        "name": "Уголовно-процессуальный кодекс Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_34481/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108252",
    },
    "КАС РФ": {
        "name": "Кодекс административного судопроизводства Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_16562/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108253",
    },
    "КоАП РФ": {
        "name": "Кодекс Российской Федерации об административных правонарушениях",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_34661/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108254",
    },
    "ГК РФ": {
        "name": "Гражданский кодекс Российской Федерации (части первая — четвёртая)",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_5142/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108248",
    },
    "УК РФ": {
        "name": "Уголовный кодекс Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_10699/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108249",
    },
    "Конституция РФ": {
        "name": "Конституция Российской Федерации",
        "consultant": "https://www.consultant.ru/document/cons_doc_LAW_28399/",
        "pravo": "http://pravo.gov.ru/proxy/ips/?doc_itself=&nd=102108247",
    },
}


def _normalize_code(name: str) -> str | None:
    """Из строки вроде 'ГПК РФ ст. 113' извлекает код закона 'ГПК РФ'."""
    if not name:
        return None
    # Типичные префиксы: ГПК РФ, АПК РФ, ст., ч., п.
    for code in LEGISLATION_REFERENCE:
        if code in name:
            return code
    # Попытка по началу строки: "ГПК РФ ст. 113" -> "ГПК РФ"
    m = re.match(r"^([А-Яа-яЁё\s]+?(?:\s+РФ)?)", name.strip())
    if m:
        key = m.group(1).strip()
        if key in LEGISLATION_REFERENCE:
            return key
    return None


def get_norm_link(rule: str, prefer: str = "consultant") -> str | None:
    """
    Возвращает ссылку на норму по строке вида «ГПК РФ ст. 113».
    prefer: 'consultant' | 'pravo'.
    """
    code = _normalize_code(rule)
    if not code:
        return None
    ref = LEGISLATION_REFERENCE.get(code)
    if not ref:
        return None
    return ref.get(prefer) or ref.get("consultant")


def get_norm_name(rule: str) -> str | None:
    """Возвращает полное название акта по краткому коду."""
    code = _normalize_code(rule)
    if not code:
        return None
    ref = LEGISLATION_REFERENCE.get(code)
    return ref.get("name") if ref else None


def format_norm_with_link(rule: str, prefer: str = "consultant") -> str:
    """
    Форматирует норму с ссылкой для вставки в текст или DOCX.
    Пример: «ГПК РФ ст. 113 (КонсультантПлюс: https://...)»
    """
    link = get_norm_link(rule, prefer=prefer)
    name = get_norm_name(rule)
    if link:
        source = "КонсультантПлюс" if prefer == "consultant" else "pravo.gov.ru"
        return f"{rule} — {name or rule} ({source}: {link})"
    return rule
