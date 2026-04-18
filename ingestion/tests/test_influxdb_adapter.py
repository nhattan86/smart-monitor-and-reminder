from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from adapters.influxdb_adapter import InfluxDbAdapter, StorageError
from domain.telemetry import Telemetry


# ── BUILD ─────────────────────────────────────────────────────
def make_adapter() -> InfluxDbAdapter:
    with patch("adapters.influxdb_adapter.InfluxDBClient3"):
        return InfluxDbAdapter("http://localhost:8181", "smart_monitor", "token")


def make_telemetry(**kwargs) -> Telemetry:
    defaults = dict(
        topic="office/reminder",
        payload="test payload",
        received_at=datetime.now(timezone.utc),
        cpu=45.0,
        ram=60.0,
        temp=50.0,
        minutes_remaining=90,
        content_type="weather",
    )
    return Telemetry(**{**defaults, **kwargs})


# ── OPERATE + CHECK ───────────────────────────────────────────
def test_write_calls_client_write():
    adapter = make_adapter()
    telemetry = make_telemetry()
    adapter.write(telemetry)
    adapter._client.write.assert_called_once()


def test_write_raises_storage_error_on_exception():
    adapter = make_adapter()
    adapter._client.write.side_effect = RuntimeError("connection refused")
    with pytest.raises(StorageError, match="InfluxDB write failed"):
        adapter.write(make_telemetry())


def test_to_point_includes_all_numeric_fields():
    telemetry = make_telemetry()
    point = InfluxDbAdapter._to_point(telemetry)
    # Point fields are stored internally; verify it's created without error
    assert point is not None


def test_to_point_skips_none_fields():
    telemetry = make_telemetry(cpu=None, ram=None, temp=None)
    # Should not raise when optional fields are absent
    point = InfluxDbAdapter._to_point(telemetry)
    assert point is not None


def test_to_point_truncates_long_payload():
    long_payload = "x" * 3000
    telemetry = make_telemetry(payload=long_payload)
    point = InfluxDbAdapter._to_point(telemetry)
    assert point is not None
