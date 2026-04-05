"""Повторные попытки сетевых вызовов с экспоненциальной задержкой."""
from __future__ import annotations

import functools
import logging
import random
import time
from collections.abc import Callable
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


def _exception_status_code(exc: BaseException) -> int | None:
    """Извлекает HTTP-код из исключения библиотек requests/gigachat."""
    code = getattr(exc, "status_code", None)
    if isinstance(code, int):
        return code
    resp = getattr(exc, "response", None)
    if resp is not None:
        sc = getattr(resp, "status_code", None)
        if isinstance(sc, int):
            return sc
    return None


def _should_retry(exc: BaseException, retry_on: tuple[Any, ...]) -> bool:
    for item in retry_on:
        if isinstance(item, int):
            if _exception_status_code(exc) == item:
                return True
        elif isinstance(item, type) and issubclass(item, BaseException):
            if isinstance(exc, item):
                return True
    return False


def retry_with_backoff(
    max_retries: int = 3,
    backoff_factor: float = 2.0,
    retry_on: tuple[Any, ...] = (
        429,
        500,
        502,
        503,
        ConnectionError,
        TimeoutError,
        OSError,
    ),
) -> Callable[[F], F]:
    """
    Декоратор: повторяет вызов при перечисленных кодах/исключениях.

    Задержка: backoff_factor**attempt + небольшой jitter (секунды).
    """

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: BaseException | None = None
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except BaseException as exc:
                    last_exc = exc
                    if attempt >= max_retries or not _should_retry(exc, retry_on):
                        raise
                    delay = float(backoff_factor) ** attempt + random.uniform(0.0, 0.5)
                    logger.warning(
                        "retry_backoff fn=%s attempt=%s delay=%.2fs err=%s",
                        func.__name__,
                        attempt + 1,
                        delay,
                        type(exc).__name__,
                    )
                    time.sleep(delay)
            assert last_exc is not None
            raise last_exc

        return wrapper  # type: ignore[return-value]

    return decorator
