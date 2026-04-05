"""HTTP health endpoint для оркестраторов и Docker HEALTHCHECK."""
from __future__ import annotations

import logging
import os
from typing import Any

from aiohttp import web

APP_VERSION: str
GIGACHAT_CREDENTIALS: str | None
HEALTH_PORT: int
try:
    from config import APP_VERSION as _AV
    from config import GIGACHAT_CREDENTIALS as _GC
    from config import HEALTH_PORT as _HP
except ImportError:
    APP_VERSION = "0.0.0"
    GIGACHAT_CREDENTIALS = None
    HEALTH_PORT = 8080
else:
    APP_VERSION = _AV
    GIGACHAT_CREDENTIALS = _GC
    HEALTH_PORT = _HP

logger = logging.getLogger(__name__)

_runner: web.AppRunner | None = None


def _chroma_status() -> str:
    try:
        from db.chroma_store import get_chroma_collection

        col = get_chroma_collection()
        col.count()
        return "connected"
    except Exception as exc:
        logger.debug("health_chroma_check: %s", type(exc).__name__)
        return "error"


async def health_handler(_request: web.Request) -> web.Response:
    """GET /health — состояние процесса, Chroma и GigaChat."""
    body: dict[str, Any] = {
        "status": "ok",
        "chroma": _chroma_status(),
        "gigachat": "enabled" if bool(GIGACHAT_CREDENTIALS) else "disabled",
        "pid": os.getpid(),
        "version": APP_VERSION,
    }
    return web.json_response(body)


async def start_health_server() -> None:
    """Запускает aiohttp на HEALTH_PORT (не блокирует event loop после await site.start())."""
    global _runner
    app = web.Application()
    app.router.add_get("/health", health_handler)
    _runner = web.AppRunner(app)
    await _runner.setup()
    site = web.TCPSite(_runner, "0.0.0.0", int(HEALTH_PORT))
    await site.start()
    logger.info("health_server_started port=%s", HEALTH_PORT)


async def stop_health_server() -> None:
    """Останавливает HTTP-сервер health."""
    global _runner
    if _runner is not None:
        await _runner.cleanup()
        _runner = None
