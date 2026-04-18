from datetime import datetime, timezone

import pytest

from domain.telemetry import Telemetry


# ── BUILD ─────────────────────────────────────────────────────
def make_telemetry(**kwargs) -> Telemetry:
    defaults = dict(
        topic="office/reminder",
        payload="hello",
        received_at=datetime.now(timezone.utc),
    )
    return Telemetry(**{**defaults, **kwargs})


# ── OPERATE + CHECK ───────────────────────────────────────────
def test_telemetry_stores_all_fields():
    t = make_telemetry(cpu=45.2, ram=62.1, temp=48.0, minutes_remaining=120, content_type="weather")
    assert t.cpu == 45.2
    assert t.ram == 62.1
    assert t.temp == 48.0
    assert t.minutes_remaining == 120
    assert t.content_type == "weather"


def test_optional_fields_default_to_none():
    t = make_telemetry()
    assert t.cpu is None
    assert t.ram is None
    assert t.temp is None
    assert t.minutes_remaining is None
    assert t.content_type is None


def test_telemetry_is_immutable():
    t = make_telemetry(cpu=10.0)
    with pytest.raises(Exception):
        t.cpu = 99.0  # type: ignore[misc]


def test_now_utc_returns_aware_datetime():
    dt = Telemetry.now_utc()
    assert dt.tzinfo is not None
