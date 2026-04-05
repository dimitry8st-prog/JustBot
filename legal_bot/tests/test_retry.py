from __future__ import annotations

import pytest
from utils.retry import retry_with_backoff


class _HttpError(Exception):
    """Исключение с кодом как у HTTP-клиентов."""

    def __init__(self, status_code: int) -> None:
        super().__init__(str(status_code))
        self.status_code = status_code


def test_retry_succeeds_after_transient(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = {"n": 0}

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 2:
            raise _HttpError(503)
        return "ok"

    wrapped = retry_with_backoff(max_retries=3, backoff_factor=0.01)(flaky)
    monkeypatch.setattr("utils.retry.time.sleep", lambda _x: None)
    assert wrapped() == "ok"
    assert calls["n"] == 2


def test_retry_exhausts(monkeypatch: pytest.MonkeyPatch) -> None:
    def always_fail() -> None:
        raise _HttpError(500)

    wrapped = retry_with_backoff(max_retries=2, backoff_factor=0.01)(always_fail)
    monkeypatch.setattr("utils.retry.time.sleep", lambda _x: None)
    with pytest.raises(_HttpError):
        wrapped()
