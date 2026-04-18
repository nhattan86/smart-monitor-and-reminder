import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    mqtt_broker: str = os.environ.get("MQTT_BROKER", "mosquitto")
    mqtt_port: int = int(os.environ.get("MQTT_PORT", "1883"))
    mqtt_topic: str = os.environ.get("MQTT_TOPIC", "office/reminder")
    gnews_api_key: str = os.environ.get("GNEWS_API_KEY", "")
    weather_lat: float = float(os.environ.get("WEATHER_LAT", "10.8231"))
    weather_lon: float = float(os.environ.get("WEATHER_LON", "106.6297"))


settings = Settings()
