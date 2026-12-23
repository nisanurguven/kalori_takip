from typing import Literal

import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from src.api.errors import register_error_handlers
from src.main import app as main_app

VALID_PROFILE = {"weight_kg": 60, "activity_level": "moderate"}


class Profile(BaseModel):
    weight_kg: float = Field(gt=0)
    activity_level: Literal["sedentary", "light", "moderate", "active", "very_active"]


@pytest.fixture
def error_client():
    app = FastAPI()
    register_error_handlers(app)

    @app.post("/profiles")
    def create_profile(profile: Profile):
        return profile

    with TestClient(app) as test_client:
        yield test_client


def test_valid_input_returns_200(error_client):
    response = error_client.post("/profiles", json=VALID_PROFILE)

    assert response.status_code == 200
    assert response.json() == {"weight_kg": 60, "activity_level": "moderate"}


def test_negative_weight_returns_400_with_turkish_field_name(error_client):
    response = error_client.post("/profiles", json={**VALID_PROFILE, "weight_kg": -5})

    assert response.status_code == 400
    assert response.json() == {"detail": "kilo 0'dan büyük olmalıdır."}


def test_unknown_activity_level_returns_400(error_client):
    response = error_client.post("/profiles", json={**VALID_PROFILE, "activity_level": "lazy"})

    assert response.status_code == 400
    assert response.json() == {"detail": "aktivite seviyesi geçersiz."}


def test_missing_field_returns_400_with_required_message(error_client):
    response = error_client.post("/profiles", json={"activity_level": "light"})

    assert response.status_code == 400
    assert "zorunlu" in response.json()["detail"]
    assert response.json() == {"detail": "kilo alanı zorunludur."}


def test_multiple_errors_are_joined_into_one_string(error_client):
    response = error_client.post("/profiles", json={"weight_kg": 0, "activity_level": "x"})

    assert response.status_code == 400
    body = response.json()
    assert list(body) == ["detail"]
    assert isinstance(body["detail"], str)
    assert body["detail"] == "kilo 0'dan büyük olmalıdır. aktivite seviyesi geçersiz."


def test_invalid_json_returns_400(error_client):
    response = error_client.post(
        "/profiles", content="{", headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "İstek gövdesi geçerli bir JSON değil."}


def test_main_app_registers_handler_and_health_still_works(client):
    assert RequestValidationError in main_app.exception_handlers

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
