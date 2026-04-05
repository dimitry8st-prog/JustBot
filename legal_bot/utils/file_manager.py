"""Безопасное создание и удаление временных файлов (152-ФЗ)."""
from __future__ import annotations

import logging
import os
import tempfile
import uuid
from pathlib import Path
from types import TracebackType
from typing import BinaryIO

try:
    from config import AUTO_DELETE_TEMP_FILES, TEMP_DIR
except ImportError:
    AUTO_DELETE_TEMP_FILES = True
    TEMP_DIR = None

logger = logging.getLogger(__name__)


def _resolve_temp_dir(explicit_dir: str | None) -> str:
    """Возвращает каталог для временных файлов."""
    base = explicit_dir if explicit_dir is not None else (TEMP_DIR or None)
    if base:
        path = Path(base)
        path.mkdir(parents=True, exist_ok=True)
        return str(path.resolve())
    return tempfile.gettempdir()


def _mask_path_for_log(path: str) -> str:
    """Маскирует полный путь в логах: остаётся только безопасный идентификатор имени."""
    p = Path(path)
    name = p.name
    if len(name) <= 8:
        return f"temp_file_<{name[:4]}…>" if name else "temp_file_<empty>"
    return f"temp_file_<{name[:4]}…{name[-4:]}>"


class SecureTempFile:
    """
    Контекстный менеджер: создаёт файл в TEMP_DIR (или переданном dir) с UUID в имени.

    При AUTO_DELETE_TEMP_FILES=True файл удаляется в __exit__ (включая при исключении).
    Поддерживает ``write`` / ``flush`` / ``close``; путь в атрибуте ``path``.
    """

    def __init__(
        self,
        suffix: str = "",
        prefix: str = "lb_",
        dir: str | None = None,
    ) -> None:
        self._suffix = suffix
        self._prefix = prefix
        self._explicit_dir = dir
        self._fh: BinaryIO | None = None
        self.path: str = ""

    def __enter__(self) -> SecureTempFile:
        directory = _resolve_temp_dir(self._explicit_dir)
        unique = uuid.uuid4().hex
        self.path = str(Path(directory) / f"{self._prefix}{unique}{self._suffix}")
        self._fh = open(self.path, "w+b")
        logger.info("secure_temp_created path=%s", _mask_path_for_log(self.path))
        return self

    def write(self, b: bytes) -> int:
        if self._fh is None:
            raise OSError("SecureTempFile: файл закрыт")
        return self._fh.write(b)

    def flush(self) -> None:
        if self._fh is not None:
            self._fh.flush()

    def close(self) -> None:
        if self._fh is not None:
            self._fh.close()
            self._fh = None

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()
        if self.path and AUTO_DELETE_TEMP_FILES:
            try:
                if os.path.exists(self.path):
                    os.unlink(self.path)
                    logger.info("secure_temp_deleted path=%s", _mask_path_for_log(self.path))
            except OSError as e:
                logger.warning(
                    "secure_temp_delete_failed path=%s err=%s",
                    _mask_path_for_log(self.path),
                    e,
                )
        elif self.path and not AUTO_DELETE_TEMP_FILES:
            logger.warning(
                "secure_temp_retained path=%s (AUTO_DELETE_TEMP_FILES=false, не рекомендуется для ПДн)",
                _mask_path_for_log(self.path),
            )
