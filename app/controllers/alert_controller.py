"""
Controller : GET /can-go-outside/{city}
"""
from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel

from app.services.alert_service import OutdoorService

router = APIRouter(tags=["Sortie"])
_service = OutdoorService()


class OutdoorResponse(BaseModel):
    city: str
    can_go_outside: bool
    temperature: float
    wind_speed: float
    description: str
    message: str


@router.get("/can-go-outside/{city}", response_model=OutdoorResponse)
def can_go_outside(
    city: str = Path(
        ...,
        openapi_examples={"exemple": {"summary": "Ville", "value": "Paris"}},
    )
):
    try:
        result = _service.can_go_outside(city)
        return OutdoorResponse(**result.__dict__)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
