import pytest

from domain.parsers import parse


# ── Payloads sampled from real app.py output ──────────────────────────────────
SYSTEM_METRICS_PAYLOAD = """\
🔥 You're doing amazing! Keep that momentum going strong!

⏰ 2h 30m remaining until 17:00
📅 3 days until weekend!

──────────────────────────────
=== SYSTEM METRICS ===
🖥️ CPU: 25.2% (2.0GHz) | RAM: 59.9% | Temp: 48.3°C
====================
"""

WEATHER_PAYLOAD = "weather_update: ☀️ 32°C | 💧 80% | 💨 12km/h | Clear"

NO_METRICS_PAYLOAD = "💧 Hydration check! Your brain needs water to stay sharp!"


# ── BUILD ─────────────────────────────────────────────────────
TOPIC = "office/reminder"


# ── OPERATE + CHECK ───────────────────────────────────────────
def test_parse_extracts_cpu():
    t = parse(TOPIC, SYSTEM_METRICS_PAYLOAD)
    assert t.cpu == pytest.approx(25.2)


def test_parse_extracts_ram():
    t = parse(TOPIC, SYSTEM_METRICS_PAYLOAD)
    assert t.ram == pytest.approx(59.9)


def test_parse_extracts_temp():
    t = parse(TOPIC, SYSTEM_METRICS_PAYLOAD)
    assert t.temp == pytest.approx(48.3)


def test_parse_extracts_minutes_remaining():
    t = parse(TOPIC, SYSTEM_METRICS_PAYLOAD)
    assert t.minutes_remaining == 150  # 2h 30m


def test_parse_extracts_content_type_from_weather():
    t = parse(TOPIC, WEATHER_PAYLOAD)
    assert t.content_type == "weather_update"


def test_parse_returns_none_fields_when_absent():
    t = parse(TOPIC, NO_METRICS_PAYLOAD)
    assert t.cpu is None
    assert t.ram is None
    assert t.temp is None
    assert t.minutes_remaining is None
    assert t.content_type is None


def test_parse_stores_topic_and_payload():
    t = parse(TOPIC, WEATHER_PAYLOAD)
    assert t.topic == TOPIC
    assert WEATHER_PAYLOAD[:100] in t.payload


def test_parse_truncates_payload_at_4096():
    long_payload = "x" * 5000
    t = parse(TOPIC, long_payload)
    assert len(t.payload) == 4096
