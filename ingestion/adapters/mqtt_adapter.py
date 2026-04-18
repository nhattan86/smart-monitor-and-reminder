import logging
from typing import Callable, Protocol

import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)

MessageHandler = Callable[[str, str], None]


class MqttConnectionError(Exception):
    """Raised when the adapter cannot establish a connection to the broker."""


class MqttAdapter:
    """
    Wraps paho-mqtt and exposes a minimal interface.
    Isolates all third-party MQTT coupling from application logic.
    """

    def __init__(self, broker: str, port: int, topic: str) -> None:
        self._broker = broker
        self._port = port
        self._topic = topic
        self._handler: MessageHandler | None = None

        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message
        self._client.on_disconnect = self._on_disconnect

    def on_message(self, handler: MessageHandler) -> None:
        self._handler = handler

    def connect(self) -> None:
        try:
            self._client.connect(self._broker, self._port, keepalive=60)
        except OSError as exc:
            raise MqttConnectionError(
                f"Cannot connect to broker at {self._broker}:{self._port}"
            ) from exc

    def loop_forever(self) -> None:
        self._client.loop_forever()

    def disconnect(self) -> None:
        self._client.disconnect()

    def _on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        if reason_code == 0:
            logger.info("Connected — subscribing to '%s'", self._topic)
            client.subscribe(self._topic)
        else:
            logger.error("Connection refused: reason_code=%s", reason_code)

    def _on_message(self, client, userdata, msg) -> None:
        if self._handler is None:
            return
        try:
            self._handler(msg.topic, msg.payload.decode("utf-8", errors="replace"))
        except Exception:
            logger.exception("Message handler raised an exception")

    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties) -> None:
        logger.warning("Disconnected from broker: reason_code=%s", reason_code)
