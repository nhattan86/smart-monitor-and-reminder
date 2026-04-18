from unittest.mock import MagicMock, patch

import pytest

from adapters.mqtt_adapter import MqttAdapter, MqttConnectionError


# ── BUILD ─────────────────────────────────────────────────────
def make_adapter() -> MqttAdapter:
    return MqttAdapter(broker="localhost", port=1883, topic="test/topic")


# ── OPERATE + CHECK ───────────────────────────────────────────
def test_connect_raises_on_os_error():
    adapter = make_adapter()
    with patch.object(adapter._client, "connect", side_effect=OSError("refused")):
        with pytest.raises(MqttConnectionError, match="Cannot connect"):
            adapter.connect()


def test_on_message_invokes_handler():
    adapter = make_adapter()
    received = []
    adapter.on_message(lambda t, p: received.append((t, p)))

    msg = MagicMock()
    msg.topic = "test/topic"
    msg.payload = b"hello world"

    adapter._on_message(None, None, msg)

    assert received == [("test/topic", "hello world")]


def test_on_message_without_handler_does_not_raise():
    adapter = make_adapter()
    msg = MagicMock()
    msg.topic = "test/topic"
    msg.payload = b"data"
    adapter._on_message(None, None, msg)  # Must not raise


def test_on_connect_subscribes_on_success():
    adapter = make_adapter()
    mock_client = MagicMock()
    adapter._on_connect(mock_client, None, None, 0, None)
    mock_client.subscribe.assert_called_once_with("test/topic")


def test_on_connect_logs_error_on_failure(caplog):
    adapter = make_adapter()
    adapter._on_connect(MagicMock(), None, None, 5, None)
    assert any("refused" in r.message.lower() or "5" in r.message for r in caplog.records)
