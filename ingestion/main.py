import logging
import os
import signal
import sys

from dotenv import load_dotenv

from adapters.influxdb_adapter import InfluxDbAdapter, StorageError
from adapters.mqtt_adapter import MqttAdapter, MqttConnectionError
from domain.parsers import parse

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

MQTT_BROKER = os.environ["MQTT_BROKER"]
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
MQTT_TOPIC = os.environ.get("MQTT_TOPIC", "office/reminder")
INFLUXDB_HOST = os.environ["INFLUXDB_HOST"]
INFLUXDB_DATABASE = os.environ["INFLUXDB_DATABASE"]
INFLUXDB_TOKEN = os.environ["INFLUXDB_TOKEN"]


def main() -> None:
    storage = InfluxDbAdapter(INFLUXDB_HOST, INFLUXDB_DATABASE, INFLUXDB_TOKEN)
    broker = MqttAdapter(MQTT_BROKER, MQTT_PORT, MQTT_TOPIC)

    def handle(topic: str, payload: str) -> None:
        telemetry = parse(topic, payload)
        try:
            storage.write(telemetry)
            logger.info(
                "Stored — cpu=%s  ram=%s  temp=%s  type=%s",
                telemetry.cpu,
                telemetry.ram,
                telemetry.temp,
                telemetry.content_type,
            )
        except StorageError as exc:
            logger.error("Storage error: %s", exc)

    broker.on_message(handle)

    def _shutdown(sig, frame) -> None:
        logger.info("Shutdown signal received")
        broker.disconnect()
        storage.close()
        sys.exit(0)

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    logger.info("Ingestion service starting — broker=%s topic=%s", MQTT_BROKER, MQTT_TOPIC)
    try:
        broker.connect()
    except MqttConnectionError as exc:
        logger.critical("Fatal: %s", exc)
        sys.exit(1)

    broker.loop_forever()


if __name__ == "__main__":
    main()
