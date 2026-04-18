import re
from datetime import datetime, timezone

from domain.telemetry import Telemetry

_CPU = re.compile(r"CPU:\s*([\d.]+)%")
_RAM = re.compile(r"RAM:\s*([\d.]+)%")
_TEMP = re.compile(r"Temp:\s*([\d.]+)")
_COUNTDOWN = re.compile(r"(\d+)h\s*(\d+)m remaining")
_CONTENT_TYPE = re.compile(
    r"^(weather_update|quote|fact|advice|trivia|news|song|mindfulness|productivity):",
    re.MULTILINE,
)


def parse(topic: str, payload: str) -> Telemetry:
    """Parse a raw MQTT payload into a Telemetry value object."""
    return Telemetry(
        topic=topic,
        payload=payload[:4096],
        received_at=datetime.now(timezone.utc),
        cpu=_extract_float(_CPU, payload),
        ram=_extract_float(_RAM, payload),
        temp=_extract_float(_TEMP, payload),
        minutes_remaining=_extract_minutes(payload),
        content_type=_extract_content_type(payload),
    )


def _extract_float(pattern: re.Pattern, text: str) -> float | None:
    m = pattern.search(text)
    return float(m.group(1)) if m else None


def _extract_minutes(text: str) -> int | None:
    m = _COUNTDOWN.search(text)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    return None


def _extract_content_type(text: str) -> str | None:
    m = _CONTENT_TYPE.search(text)
    return m.group(1) if m else None
