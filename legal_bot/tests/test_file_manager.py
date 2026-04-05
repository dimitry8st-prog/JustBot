from __future__ import annotations

import os
from pathlib import Path

from utils.file_manager import SecureTempFile


def test_secure_temp_file_creates_and_deletes(tmp_path: Path) -> None:
    d = tmp_path / "temp_test"
    d.mkdir()
    saved_path: str = ""
    with SecureTempFile(dir=str(d), suffix=".bin") as f:
        saved_path = f.path
        f.write(b"pdftest")
        f.flush()
        assert os.path.exists(saved_path)
    assert not os.path.exists(saved_path), "Файл не удалён после выхода из контекста"
