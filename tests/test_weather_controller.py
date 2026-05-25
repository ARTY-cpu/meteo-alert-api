"""
Tests web du WeatherController.
Le WeatherService est mocké via dependency_overrides de FastAPI.
Aucun appel réseau réel.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from app.main import app
from app.services.weather_service import WeatherData, ForecastEntry

# ── Données de test ───────────────────────────────────────────────────────────

MOCK_WEATHER = WeatherData(
    city="Paris", country="FR", temperature=22.5, feels_like=21.0,
    temp_min=18.0, temp_max=25.0, humidity=60, wind_speed=3.5,
    description="ciel dégagé", icon="01d",
)

MOCK_FORECAST = [
    ForecastEntry(datetime="2024-06-15 12:00:00", temperature=24.0, humidity=55, wind_speed=4.0, description="peu nuageux"),
    ForecastEntry(datetime="2024-06-15 15:00:00", temperature=26.5, humidity=50, wind_speed=5.2, description="ensoleillé"),
]


@pytest.fixture
def client():
    return TestClient(app)


# ── GET /weather/current ──────────────────────────────────────────────────────

class TestGetCurrentWeather:
    def test_returns_200_with_valid_city(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_current_weather.return_value = MOCK_WEATHER
            response = client.get("/weather/current?city=Paris")
        assert response.status_code == 200

    def test_response_contains_expected_fields(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_current_weather.return_value = MOCK_WEATHER
            response = client.get("/weather/current?city=Paris")
        data = response.json()
        assert data["city"] == "Paris"
        assert data["temperature"] == 22.5
        assert data["humidity"] == 60

    def test_returns_422_without_city_param(self, client):
        response = client.get("/weather/current")
        assert response.status_code == 422

    def test_returns_502_on_service_error(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_current_weather.side_effect = Exception("API indisponible")
            response = client.get("/weather/current?city=Paris")
        assert response.status_code == 502
        assert "API météo" in response.json()["detail"]


# ── GET /weather/forecast ─────────────────────────────────────────────────────

class TestGetForecast:
    def test_returns_200_with_valid_city(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_forecast.return_value = MOCK_FORECAST
            response = client.get("/weather/forecast?city=Paris")
        assert response.status_code == 200

    def test_returns_list_of_entries(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_forecast.return_value = MOCK_FORECAST
            response = client.get("/weather/forecast?city=Paris")
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 2
        assert data[0]["datetime"] == "2024-06-15 12:00:00"

    def test_returns_empty_list_when_no_forecast(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_forecast.return_value = []
            response = client.get("/weather/forecast?city=Paris")
        assert response.json() == []

    def test_returns_502_on_service_error(self, client):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            mock_svc.get_forecast.side_effect = Exception("Timeout")
            response = client.get("/weather/forecast?city=Paris")
        assert response.status_code == 502


# ── GET /weather/convert ──────────────────────────────────────────────────────

class TestConvertTemperature:
    @pytest.mark.parametrize("celsius, expected_f", [
        (0, 32.0),
        (100, 212.0),
        (20, 68.0),
    ])
    def test_conversion_values(self, client, celsius, expected_f):
        with patch("app.controllers.weather_controller._service") as mock_svc:
            from app.services.weather_service import WeatherService
            real_svc = WeatherService()
            mock_svc.celsius_to_fahrenheit.side_effect = real_svc.celsius_to_fahrenheit
            response = client.get(f"/weather/convert?celsius={celsius}")
        assert response.status_code == 200
        assert response.json()["fahrenheit"] == expected_f

    def test_returns_422_without_param(self, client):
        response = client.get("/weather/convert")
        assert response.status_code == 422
