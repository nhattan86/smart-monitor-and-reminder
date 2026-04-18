import logging

from influxdb_client_3 import InfluxDBClient3, Point

from domain.telemetry import Telemetry

logger = logging.getLogger(__name__)


class StorageError(Exception):
    """Raised when writing to InfluxDB fails."""


class InfluxDbAdapter:
    """
    Wraps influxdb3-python and isolates InfluxDB 3 coupling.
    Apply the Adapter pattern: call write(), never touch the raw client elsewhere.
    """

    def __init__(self, host: str, database: str, token: str) -> None:
        self._client = InfluxDBClient3(host=host, database=database, token=token)

    def write(self, telemetry: Telemetry) -> None:
        try:
            self._client.write(record=self._to_point(telemetry))
            logger.debug("Wrote telemetry for topic=%s", telemetry.topic)
        except Exception as exc:
            raise StorageError(f"InfluxDB write failed: {exc}") from exc

    def close(self) -> None:
        self._client.close()

    @staticmethod
    def _to_point(t: Telemetry) -> Point:
        point = (
            Point("mqtt_telemetry")
            .tag("topic", t.topic)
            .field("payload", t.payload[:2048])
        )
        if t.cpu is not None:
            point = point.field("cpu", t.cpu)
        if t.ram is not None:
            point = point.field("ram", t.ram)
        if t.temp is not None:
            point = point.field("temp", t.temp)
        if t.minutes_remaining is not None:
            point = point.field("minutes_remaining", t.minutes_remaining)
        if t.content_type is not None:
            point = point.tag("content_type", t.content_type)
        return point
