"""
Couche Services : logique métier météo.
Transforme les données brutes de la couche Data en modèles propres.
"""
from dataclasses import dataclass

from app.data.weather_repository import WeatherRepository


@dataclass
class WeatherData:
    city: str
    country: str
    temperature: float          # °C
    feels_like: float           # °C
    temp_min: float             # °C
    temp_max: float             # °C
    humidity: int               # %
    wind_speed: float           # m/s
    description: str
    icon: str


@dataclass
class ForecastEntry:
    datetime: str
    temperature: float
    humidity: int
    wind_speed: float
    description: str


class WeatherService:
    def __init__(self, repository: WeatherRepository | None = None):
        self._repo = repository or WeatherRepository()

    def get_current_weather(self, city: str) -> WeatherData:
        """Retourne la météo actuelle parsée pour une ville."""
        raw = self._repo.fetch_weather_by_city(city)
        return self._parse_current(raw)

    def get_forecast(self, city: str) -> list[ForecastEntry]:
        """Retourne les prévisions sur 24h pour une ville."""
        raw = self._repo.fetch_forecast_by_city(city)
        # Normalize each forecast entry into the domain model.
        return [self._parse_forecast_entry(entry) for entry in raw.get("list", [])]

    def celsius_to_fahrenheit(self, celsius: float) -> float:
        """Conversion °C → °F."""
        return round(celsius * 9 / 5 + 32, 2)

    # ── Parseurs privés ───────────────────────────────────────────────────────

    def _parse_current(self, raw: dict) -> WeatherData:
        main = raw["main"]
        wind = raw.get("wind", {})
        weather = raw["weather"][0]
        sys = raw.get("sys", {})
        return WeatherData(
            city=raw["name"],
            country=sys.get("country", ""),
            temperature=round(main["temp"], 1),
            feels_like=round(main["feels_like"], 1),
            temp_min=round(main["temp_min"], 1),
            temp_max=round(main["temp_max"], 1),
            humidity=main["humidity"],
            wind_speed=round(wind.get("speed", 0.0), 1),
            description=weather["description"],
            icon=weather["icon"],
        )

    def _parse_forecast_entry(self, entry: dict) -> ForecastEntry:
        main = entry["main"]
        wind = entry.get("wind", {})
        weather = entry["weather"][0]
        return ForecastEntry(
            datetime=entry["dt_txt"],
            temperature=round(main["temp"], 1),
            humidity=main["humidity"],
            wind_speed=round(wind.get("speed", 0.0), 1),
            description=weather["description"],
        )
