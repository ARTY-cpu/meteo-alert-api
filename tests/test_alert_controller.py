"""
Tests web de GET /can-go-outside/{city}.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
from app.services.alert_service import OutdoorResult

client = TestClient(app)

CAN_GO = OutdoorResult("Paris", True, 20.0, 2.0, "ciel dégagé", "✅ Vous pouvez sortir à Paris !")
CANT_GO = OutdoorResult("Paris", False, 8.0, 12.0, "pluie légère", "❌ Restez chez vous à Paris.")


def test_returns_200():
    with patch("app.controllers.alert_controller._service") as m:
        m.can_go_outside.return_value = CAN_GO
        assert client.get("/can-go-outside/Paris").status_code == 200

def test_can_go_outside_true():
    with patch("app.controllers.alert_controller._service") as m:
        m.can_go_outside.return_value = CAN_GO
        assert client.get("/can-go-outside/Paris").json()["can_go_outside"] is True

def test_can_go_outside_false():
    with patch("app.controllers.alert_controller._service") as m:
        m.can_go_outside.return_value = CANT_GO
        assert client.get("/can-go-outside/Paris").json()["can_go_outside"] is False

def test_city_forwarded_to_service():
    with patch("app.controllers.alert_controller._service") as m:
        m.can_go_outside.return_value = CAN_GO
        client.get("/can-go-outside/Lyon")
    m.can_go_outside.assert_called_once_with("Lyon")

def test_returns_502_on_error():
    with patch("app.controllers.alert_controller._service") as m:
        m.can_go_outside.side_effect = Exception("API down")
        assert client.get("/can-go-outside/Paris").status_code == 502
