"""
Couche Controller : routes HTTP pour la météo.
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services.weather_service import WeatherService

router = APIRouter(prefix="/weather", tags=["Météo"])
_service = WeatherService()


# ── Schémas de réponse ────────────────────────────────────────────────────────

class WeatherResponse(BaseModel):
    city: str
    country: str
    temperature: float
    feels_like: float
    temp_min: float
    temp_max: float
    humidity: int
    wind_speed: float
    description: str
    icon: str


class ForecastEntryResponse(BaseModel):
    datetime: str
    temperature: float
    humidity: int
    wind_speed: float
    description: str


# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("/current", response_model=WeatherResponse, summary="Météo actuelle d'une ville")
def get_current_weather(
    city: str = Query(
        ...,
        description="Nom de la ville",
        openapi_examples={"exemple": {"summary": "Ville", "value": "Paris"}},
    )
):
    try:
        data = _service.get_current_weather(city)
        return WeatherResponse(**data.__dict__)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Erreur API météo : {str(e)}")


@router.get("/forecast", response_model=list[ForecastEntryResponse], summary="Prévisions 24h")
def get_forecast(
    city: str = Query(
        ...,
        description="Nom de la ville",
        openapi_examples={"exemple": {"summary": "Ville", "value": "Lyon"}},
    )
):
    try:
        entries = _service.get_forecast(city)
        return [ForecastEntryResponse(**e.__dict__) for e in entries]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Erreur API météo : {str(e)}")


@router.get(
    "/convert",
    summary="Conversion °C → °F",
    response_model=dict,
)
def convert_temperature(
    celsius: float = Query(
        ...,
        description="Température en °C",
        openapi_examples={"exemple": {"summary": "Température", "value": 20.0}},
    )
):
    fahrenheit = _service.celsius_to_fahrenheit(celsius)
    return {"celsius": celsius, "fahrenheit": fahrenheit}
