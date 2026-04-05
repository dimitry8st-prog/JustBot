from __future__ import annotations

from utils.logger import mask_pii


def test_mask_pii_phone_and_passport() -> None:
    s = "тел +7 999 123-45-67 паспорт 1234 567890"
    out = mask_pii(s)
    assert "[ТЕЛЕФОН]" in out
    assert "[ПАСПОРТ]" in out
