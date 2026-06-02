"""
Service : peut-on sortir aujourd'hui ?
Règles : pas de pluie, température entre 15°C et 25°C, vent < 5 m/s.
"""
from dataclasses import dataclass

from app.services.weather_service import WeatherService

RAIN_KEYWORDS = ("pluie", "rain", "drizzle", "bruine", "averse", "orage", "thunderstorm", "shower")
TEMP_MIN, TEMP_MAX, WIND_MAX = 15.0, 25.0, 5.0


@dataclass
class OutdoorResult:
    city: str
    can_go_outside: bool
    temperature: float
    wind_speed: float
    description: str
    message: str


class OutdoorService:
    def __init__(self, weather_service: WeatherService | None = None):
        self._weather = weather_service or WeatherService()

    def can_go_outside(self, city: str) -> OutdoorResult:
        w = self._weather.get_current_weather(city)
        # Apply the outdoor rules to current conditions.
        raining = any(kw in w.description.lower() for kw in RAIN_KEYWORDS)
        temp_ok = TEMP_MIN <= w.temperature <= TEMP_MAX
        wind_ok = w.wind_speed < WIND_MAX
        can_go = not raining and temp_ok and wind_ok
        message = (
            f"✅ Vous pouvez sortir à {w.city} ! {w.temperature}°C, {w.description}, vent {w.wind_speed} m/s."
            if can_go else
            f"❌ Restez chez vous à {w.city}. {w.temperature}°C, {w.description}, vent {w.wind_speed} m/s."
        )
        return OutdoorResult(w.city, can_go, w.temperature, w.wind_speed, w.description, message)
