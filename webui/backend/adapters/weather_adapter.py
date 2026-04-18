from dataclasses import dataclass

import httpx

from config import settings
from exceptions import WeatherFetchError

_WMO_CODES: dict[int, tuple[str, str]] = {
    0: ("☀️", "Clear"),
    1: ("🌤️", "Mainly Clear"),
    2: ("⛅", "Partly Cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Foggy"),
    48: ("🌫️", "Icy Fog"),
    51: ("🌦️", "Light Drizzle"),
    61: ("🌧️", "Light Rain"),
    63: ("🌧️", "Moderate Rain"),
    71: ("❄️", "Light Snow"),
    80: ("🌦️", "Rain Showers"),
    95: ("⛈️", "Thunderstorm"),
}

_BASE_URL = "https://api.open-meteo.com/v1/forecast"


@dataclass(frozen=True)
class WeatherData:
    temperature: float
    humidity: int
    wind_speed: float
    condition: str
    emoji: str
    advice: str


class WeatherAdapter:
    """Fetches current weather for HCMC from Open-Meteo (no API key required)."""

    async def fetch(self) -> WeatherData:
        params = {
            "latitude": settings.weather_lat,
            "longitude": settings.weather_lon,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "timezone": "Asia/Bangkok",
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(_BASE_URL, params=params)
                response.raise_for_status()
                return self._parse(response.json())
        except Exception as exc:
            raise WeatherFetchError(f"Open-Meteo request failed: {exc}") from exc

    @staticmethod
    def _parse(data: dict) -> WeatherData:
        current = data.get("current", {})
        code = current.get("weather_code", 0)
        emoji, condition = _WMO_CODES.get(code, ("🌤️", "Unknown"))
        temp = current.get("temperature_2m", 0.0)
        advice = "🥵 Stay cool!" if temp > 32 else "😊 Have a great day!"
        return WeatherData(
            temperature=temp,
            humidity=current.get("relative_humidity_2m", 0),
            wind_speed=current.get("wind_speed_10m", 0.0),
            condition=condition,
            emoji=emoji,
            advice=advice,
        )
