from __future__ import annotations

import json

import pytest
from aiohttp.test_utils import make_mocked_request
from bot import health as health_mod


@pytest.mark.asyncio
async def test_health_handler_returns_ok_json() -> None:
    req = make_mocked_request("GET", "/health")
    resp = await health_mod.health_handler(req)
    assert resp.status == 200
    if isinstance(getattr(resp, "body", None), (bytes, bytearray)):
        data = json.loads(bytes(resp.body).decode("utf-8"))
    else:
        data = json.loads(str(resp.text))
    assert data.get("status") == "ok"
    assert data.get("chroma") in ("connected", "error")
    assert data.get("gigachat") in ("enabled", "disabled")
    assert "pid" in data
