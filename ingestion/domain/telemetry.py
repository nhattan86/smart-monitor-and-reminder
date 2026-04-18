from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Telemetry:
    """Immutable domain model representing a single MQTT message event."""

    topic: str
    payload: str
    received_at: datetime
    cpu: float | None = None
    ram: float | None = None
    temp: float | None = None
    minutes_remaining: int | None = None
    content_type: str | None = None

    @staticmethod
    def now_utc() -> datetime:
        return datetime.now(timezone.utc)
