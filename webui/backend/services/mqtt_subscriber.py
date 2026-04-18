import asyncio
import logging
import threading
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from config import settings

logger = logging.getLogger(__name__)


class MqttSubscriber:
    """
    Subscribes to MQTT and pushes messages to the WsManager.
    Runs paho's loop in a dedicated background thread to avoid
    blocking the asyncio event loop.
    """

    def __init__(self, ws_manager) -> None:
        self._ws_manager = ws_manager
        self._loop: asyncio.AbstractEventLoop | None = None
        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="webui-subscriber")
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message
        self._client.on_disconnect = self._on_disconnect

    def start(self) -> None:
        self._loop = asyncio.get_event_loop()
        try:
            self._client.connect(settings.mqtt_broker, settings.mqtt_port, keepalive=60)
            thread = threading.Thread(target=self._client.loop_forever, daemon=True)
            thread.start()
            logger.info("MQTT subscriber started — broker=%s topic=%s", settings.mqtt_broker, settings.mqtt_topic)
        except OSError as exc:
            logger.error("MQTT subscriber cannot connect: %s", exc)

    def stop(self) -> None:
        self._client.disconnect()

    def _on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        if reason_code == 0:
            client.subscribe(settings.mqtt_topic)
            logger.info("MQTT subscriber connected and subscribed")
        else:
            logger.warning("MQTT subscriber connection refused: %s", reason_code)

    def _on_message(self, client, userdata, msg) -> None:
        payload = msg.payload.decode("utf-8", errors="replace")
        event = {
            "type": "mqtt",
            "topic": msg.topic,
            "payload": payload[:2048],
            "ts": datetime.now(timezone.utc).isoformat(),
        }
        if self._loop:
            asyncio.run_coroutine_threadsafe(
                self._ws_manager.broadcast(event), self._loop
            )

    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties) -> None:
        logger.warning("MQTT subscriber disconnected: %s", reason_code)
