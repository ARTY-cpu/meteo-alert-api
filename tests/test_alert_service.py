"""
Tests unitaires de OutdoorService.
"""
from unittest.mock import MagicMock

import pytest

from app.services.alert_service import TEMP_MAX, TEMP_MIN, WIND_MAX, OutdoorService
from app.services.weather_service import WeatherData, WeatherService


def make_weather(**kwargs) -> WeatherData:
    defaults = dict(city="Paris", country="FR", temperature=20.0, feels_like=19.0,
                    temp_min=18.0, temp_max=22.0, humidity=50, wind_speed=2.0,
                    description="ciel dégagé", icon="01d")
    return WeatherData(**{**defaults, **kwargs})


@pytest.fixture
def service():
    mock = MagicMock(spec=WeatherService)
    mock.get_current_weather.return_value = make_weather()
    return OutdoorService(weather_service=mock)


def make_service(weather: WeatherData) -> OutdoorService:
    mock = MagicMock(spec=WeatherService)
    mock.get_current_weather.return_value = weather
    return OutdoorService(weather_service=mock)


# ── Conditions idéales ────────────────────────────────────────────────────────

def test_can_go_outside_in_perfect_conditions(service):
    assert service.can_go_outside("Paris").can_go_outside is True

def test_message_positive_when_ok(service):
    assert "✅" in service.can_go_outside("Paris").message

def test_result_contains_actual_values(service):
    r = service.can_go_outside("Paris")
    assert r.temperature == 20.0 and r.wind_speed == 2.0

# ── Pluie ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("desc", ["pluie légère", "rain", "drizzle", "bruine", "averse", "orage", "thunderstorm", "shower rain", "PLUIE"])
def test_cannot_go_when_raining(desc):
    assert make_service(make_weather(description=desc)).can_go_outside("Paris").can_go_outside is False

def test_can_go_when_cloudy():
    assert make_service(make_weather(description="nuageux")).can_go_outside("Paris").can_go_outside is True

# ── Température ───────────────────────────────────────────────────────────────

def test_too_cold_blocks(service):
    assert make_service(make_weather(temperature=10.0)).can_go_outside("Paris").can_go_outside is False

def test_too_hot_blocks():
    assert make_service(make_weather(temperature=30.0)).can_go_outside("Paris").can_go_outside is False

def test_exact_min_temp_ok():
    assert make_service(make_weather(temperature=TEMP_MIN)).can_go_outside("Paris").can_go_outside is True

def test_exact_max_temp_ok():
    assert make_service(make_weather(temperature=TEMP_MAX)).can_go_outside("Paris").can_go_outside is True

def test_just_below_min_blocks():
    assert make_service(make_weather(temperature=TEMP_MIN - 0.1)).can_go_outside("Paris").can_go_outside is False

def test_just_above_max_blocks():
    assert make_service(make_weather(temperature=TEMP_MAX + 0.1)).can_go_outside("Paris").can_go_outside is False

# ── Vent ──────────────────────────────────────────────────────────────────────

def test_too_much_wind_blocks():
    assert make_service(make_weather(wind_speed=10.0)).can_go_outside("Paris").can_go_outside is False

def test_wind_at_max_blocks():
    assert make_service(make_weather(wind_speed=WIND_MAX)).can_go_outside("Paris").can_go_outside is False

def test_wind_just_below_max_ok():
    assert make_service(make_weather(wind_speed=WIND_MAX - 0.1)).can_go_outside("Paris").can_go_outside is True

# ── Combinaisons ──────────────────────────────────────────────────────────────

def test_all_bad_conditions_blocked():
    assert make_service(make_weather(temperature=5.0, wind_speed=15.0, description="pluie")).can_go_outside("Paris").can_go_outside is False

def test_message_negative_when_blocked():
    assert "❌" in make_service(make_weather(description="pluie")).can_go_outside("Paris").message
