"""Profil akışının uçtan uca testleri: gerçek get_db, init_db ve dosya tabanlı SQLite."""

from fastapi.testclient import TestClient
from sqlalchemy import inspect

from src.main import app

PROFILE = {
    "age": 25,
    "sex": "female",
    "weight_kg": 60,
    "height_cm": 165,
    "activity_level": "moderate",
    "goal": "maintain",
}


def _create_user(client, **changes):
    response = client.post("/api/users", json={**PROFILE, **changes})
    assert response.status_code == 201
    return response.json()["id"]


def test_startup_creates_tables(test_db):
    assert inspect(test_db).get_table_names() == []

    with TestClient(app):
        assert {"users", "foods", "meal_entries"} <= set(inspect(test_db).get_table_names())


def test_profile_flow_updates_energy_plan(integration_client):
    user_url = f"/api/users/{_create_user(integration_client)}"
    plan = integration_client.get(f"{user_url}/energy-plan")
    assert plan.status_code == 200
    assert plan.json()["target_kcal"] == 2085.1

    updated = {**PROFILE, "weight_kg": 70, "activity_level": "active", "goal": "lose"}
    assert integration_client.put(user_url, json=updated).status_code == 200

    # BMR 700 + 1031.25 - 125 - 161 = 1445.25; TDEE * 1.725 = 2493.06; hedef - 500 = 1993.06
    plan = integration_client.get(f"{user_url}/energy-plan")
    assert plan.status_code == 200
    assert plan.json() == {
        "bmr": 1445.2,
        "tdee": 2493.1,
        "target_kcal": 1993.1,
        "protein_g": 124.6,
        "carbs_g": 249.1,
        "fat_g": 55.4,
    }


def test_partial_update_is_rejected_and_plan_is_unchanged(integration_client):
    user_url = f"/api/users/{_create_user(integration_client)}"
    plan_before = integration_client.get(f"{user_url}/energy-plan").json()

    response = integration_client.put(user_url, json={"weight_kg": 70})

    assert response.status_code == 400
    detail = response.json()["detail"]
    for field in ("yaş", "cinsiyet", "boy", "aktivite seviyesi", "hedef"):
        assert f"{field} alanı zorunludur." in detail
    assert integration_client.get(f"{user_url}/energy-plan").json() == plan_before


def test_updating_one_user_does_not_affect_another(integration_client):
    first_id = _create_user(integration_client)
    second_id = _create_user(integration_client, sex="male", weight_kg=80)
    assert first_id != second_id
    second_before = integration_client.get(f"/api/users/{second_id}").json()

    response = integration_client.put(f"/api/users/{first_id}", json={**PROFILE, "weight_kg": 70})

    assert response.status_code == 200
    assert integration_client.get(f"/api/users/{second_id}").json() == second_before


def test_profile_survives_app_restart(test_db):
    with TestClient(app) as client:
        user_id = _create_user(client)

    with TestClient(app) as client:
        response = client.get(f"/api/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {"id": user_id, **PROFILE}
