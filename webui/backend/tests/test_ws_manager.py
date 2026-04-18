import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from services.ws_manager import WsManager


# ── BUILD ─────────────────────────────────────────────────────
@pytest.fixture
def manager():
    return WsManager()


def make_mock_ws():
    ws = MagicMock()
    ws.accept = AsyncMock()
    ws.send_text = AsyncMock()
    return ws


# ── OPERATE + CHECK ───────────────────────────────────────────
@pytest.mark.asyncio
async def test_connect_adds_client(manager):
    ws = make_mock_ws()
    await manager.connect(ws)
    assert manager.connection_count == 1


@pytest.mark.asyncio
async def test_disconnect_removes_client(manager):
    ws = make_mock_ws()
    await manager.connect(ws)
    manager.disconnect(ws)
    assert manager.connection_count == 0


@pytest.mark.asyncio
async def test_broadcast_sends_to_all_clients(manager):
    ws1 = make_mock_ws()
    ws2 = make_mock_ws()
    await manager.connect(ws1)
    await manager.connect(ws2)

    await manager.broadcast({"type": "test", "payload": "hello"})

    ws1.send_text.assert_called_once()
    ws2.send_text.assert_called_once()
    sent = json.loads(ws1.send_text.call_args[0][0])
    assert sent["type"] == "test"


@pytest.mark.asyncio
async def test_broadcast_removes_dead_connections(manager):
    ws = make_mock_ws()
    ws.send_text.side_effect = Exception("client gone")
    await manager.connect(ws)

    await manager.broadcast({"type": "ping"})

    assert manager.connection_count == 0
