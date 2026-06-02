"""
Tests unitaires de WeatherService.
La couche Data est mockée : aucun appel réseau réel.
"""
from unittest.mock import MagicMock

import pytest

from app.data.weather_repository import WeatherRepository
from app.services.weather_service import ForecastEntry, WeatherData, WeatherService

# ── Fixtures ──────────────────────────────────────────────────────────────────

RAW_CURRENT = {
    "name": "Paris",
    "sys": {"country": "FR"},
    "main": {
        "temp": 22.5,
        "feels_like": 21.0,
        "temp_min": 18.0,
        "temp_max": 25.0,
        "humidity": 60,
    },
    "wind": {"speed": 3.5},
    "weather": [{"description": "ciel dégagé", "icon": "01d"}],
}

RAW_FORECAST = {
    "list": [
        {
            "dt_txt": "2024-06-15 12:00:00",
            "main": {"temp": 24.0, "humidity": 55},
            "wind": {"speed": 4.0},
            "weather": [{"description": "peu nuageux", "icon": "02d"}],
        },
        {
            "dt_txt": "2024-06-15 15:00:00",
            "main": {"temp": 26.5, "humidity": 50},
            "wind": {"speed": 5.2},
            "weather": [{"description": "ensoleillé", "icon": "01d"}],
        },
    ]
}


@pytest.fixture
def mock_repo():
    repo = MagicMock(spec=WeatherRepository)
    repo.fetch_weather_by_city.return_value = RAW_CURRENT
    repo.fetch_forecast_by_city.return_value = RAW_FORECAST
    return repo


@pytest.fixture
def service(mock_repo):
    return WeatherService(repository=mock_repo)


# ── Tests get_current_weather ─────────────────────────────────────────────────

class TestGetCurrentWeather:
    def test_returns_weather_data_instance(self, service):
        result = service.get_current_weather("Paris")
        assert isinstance(result, WeatherData)

    def test_city_and_country(self, service):
        result = service.get_current_weather("Paris")
        assert result.city == "Paris"
        assert result.country == "FR"

    def test_temperature_is_rounded(self, service):
        result = service.get_current_weather("Paris")
        assert result.temperature == 22.5

    def test_humidity_is_integer(self, service):
        result = service.get_current_weather("Paris")
        assert isinstance(result.humidity, int)
        assert result.humidity == 60

    def test_wind_speed(self, service):
        result = service.get_current_weather("Paris")
        assert result.wind_speed == 3.5

    def test_description(self, service):
        result = service.get_current_weather("Paris")
        assert result.description == "ciel dégagé"

    def test_repo_called_with_city(self, service, mock_repo):
        service.get_current_weather("Lyon")
        mock_repo.fetch_weather_by_city.assert_called_once_with("Lyon")

    def test_missing_wind_defaults_to_zero(self, mock_repo):
        raw_no_wind = {**RAW_CURRENT, "wind": {}}
        mock_repo.fetch_weather_by_city.return_value = raw_no_wind
        svc = WeatherService(repository=mock_repo)
        result = svc.get_current_weather("Paris")
        assert result.wind_speed == 0.0


# ── Tests get_forecast ────────────────────────────────────────────────────────

class TestGetForecast:
    def test_returns_list_of_forecast_entries(self, service):
        result = service.get_forecast("Paris")
        assert isinstance(result, list)
        assert all(isinstance(e, ForecastEntry) for e in result)

    def test_correct_number_of_entries(self, service):
        result = service.get_forecast("Paris")
        assert len(result) == 2

    def test_entry_fields(self, service):
        entry = service.get_forecast("Paris")[0]
        assert entry.datetime == "2024-06-15 12:00:00"
        assert entry.temperature == 24.0
        assert entry.humidity == 55
        assert entry.wind_speed == 4.0

    def test_empty_forecast_list(self, mock_repo):
        mock_repo.fetch_forecast_by_city.return_value = {"list": []}
        svc = WeatherService(repository=mock_repo)
        assert svc.get_forecast("Paris") == []


# ── Tests celsius_to_fahrenheit ───────────────────────────────────────────────

class TestCelsiusToFahrenheit:
    @pytest.mark.parametrize("celsius, expected", [
        (0, 32.0),
        (100, 212.0),
        (-40, -40.0),
        (20, 68.0),
        (37, 98.6),
    ])
    def test_conversion(self, service, celsius, expected):
        assert service.celsius_to_fahrenheit(celsius) == expected
