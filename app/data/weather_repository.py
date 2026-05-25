"""
Couche Data : accès à l'API externe OpenWeatherMap.
"""
import os
import httpx

OPENWEATHER_BASE_URL = "https://api.openweathermap.org/data/2.5"


class WeatherRepository:
    def __init__(self, api_key: str | None = None, http_client: httpx.Client | None = None):
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY", "demo_key")
        self._client = http_client  # permet l'injection pour les tests

    def _get_client(self) -> httpx.Client:
        return self._client or httpx.Client(timeout=10.0)

    def fetch_weather_by_city(self, city: str) -> dict:
        """Appelle OpenWeatherMap et retourne les données brutes JSON."""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric",
            "lang": "fr",
        }
        client = self._get_client()
        response = client.get(f"{OPENWEATHER_BASE_URL}/weather", params=params)
        response.raise_for_status()
        return response.json()

    def fetch_forecast_by_city(self, city: str, count: int = 8) -> dict:
        """Récupère les prévisions sur 24h (8 créneaux de 3h)."""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric",
            "lang": "fr",
            "cnt": count,
        }
        client = self._get_client()
        response = client.get(f"{OPENWEATHER_BASE_URL}/forecast", params=params)
        response.raise_for_status()
        return response.json()
