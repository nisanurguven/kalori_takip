import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app

VALID_PROFILE = {
    "age": 25,
    "sex": "female",
    "weight_kg": 60,
    "height_cm": 165,
    "activity_level": "moderate",
    "goal": "maintain",
}
NOT_FOUND = {"detail": "Kullanıcı bulunamadı."}

INVALID_PROFILES = [
    ({**VALID_PROFILE, "weight_kg": -5}, "kilo en az 30 olmalıdır."),
    ({**VALID_PROFILE, "weight_kg": 301}, "kilo en fazla 300 olmalıdır."),
    ({**VALID_PROFILE, "age": 14}, "yaş en az 15 olmalıdır."),
    ({**VALID_PROFILE, "age": 101}, "yaş en fazla 100 olmalıdır."),
    ({**VALID_PROFILE, "height_cm": 119}, "boy en az 120 olmalıdır."),
    ({**VALID_PROFILE, "height_cm": 251}, "boy en fazla 250 olmalıdır."),
    ({**VALID_PROFILE, "activity_level": "lazy"}, "aktivite seviyesi geçersiz."),
    ({**VALID_PROFILE, "sex": "other"}, "cinsiyet geçersiz."),
    ({**VALID_PROFILE, "goal": "bulk"}, "hedef geçersiz."),
    ({k: v for k, v in VALID_PROFILE.items() if k != "age"}, "yaş alanı zorunludur."),
]


@pytest.fixture
def users_client(client):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield client
    app.dependency_overrides.pop(get_db, None)
    engine.dispose()


@pytest.fixture
def user_id(users_client):
    return users_client.post("/api/users", json=VALID_PROFILE).json()["id"]


def test_create_user_returns_201(users_client):
    response = users_client.post("/api/users", json=VALID_PROFILE)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **VALID_PROFILE}


@pytest.mark.parametrize(
    "limits",
    [
        {"age": 15, "weight_kg": 30, "height_cm": 120},
        {"age": 100, "weight_kg": 300, "height_cm": 250},
    ],
)
def test_create_user_accepts_boundary_values(users_client, limits):
    assert users_client.post("/api/users", json={**VALID_PROFILE, **limits}).status_code == 201


@pytest.mark.parametrize(("profile", "detail"), INVALID_PROFILES)
def test_create_user_with_invalid_profile_returns_400(users_client, profile, detail):
    response = users_client.post("/api/users", json=profile)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}


def test_get_user_returns_saved_profile(users_client, user_id):
    response = users_client.get(f"/api/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {"id": user_id, **VALID_PROFILE}


def test_get_unknown_user_returns_404(users_client):
    response = users_client.get("/api/users/999999")

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


@pytest.mark.parametrize("bad_id", ["abc", "0", str(2**63)])
def test_get_user_with_invalid_id_returns_400(users_client, bad_id):
    assert users_client.get(f"/api/users/{bad_id}").status_code == 400


def test_update_user_saves_new_profile(users_client, user_id):
    updated = {**VALID_PROFILE, "weight_kg": 58.5, "goal": "lose"}

    response = users_client.put(f"/api/users/{user_id}", json=updated)

    assert response.status_code == 200
    assert response.json() == {"id": user_id, **updated}
    assert users_client.get(f"/api/users/{user_id}").json() == {"id": user_id, **updated}


def test_update_unknown_user_returns_404(users_client):
    response = users_client.put("/api/users/999999", json=VALID_PROFILE)

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


@pytest.mark.parametrize(("profile", "detail"), INVALID_PROFILES)
def test_invalid_update_returns_400_and_keeps_profile(users_client, user_id, profile, detail):
    response = users_client.put(f"/api/users/{user_id}", json=profile)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}
    assert users_client.get(f"/api/users/{user_id}").json() == {"id": user_id, **VALID_PROFILE}


def test_energy_plan_prd_example(users_client, user_id):
    response = users_client.get(f"/api/users/{user_id}/energy-plan")

    # BMR 1345.25, TDEE 1345.25 * 1.55 = 2085.1375; 1345.25 tek ondalığa 1345.2 olarak yuvarlanır
    assert response.status_code == 200
    assert response.json() == {
        "bmr": 1345.2,
        "tdee": 2085.1,
        "target_kcal": 2085.1,
        "protein_g": 130.3,
        "carbs_g": 260.6,
        "fat_g": 57.9,
    }


def test_energy_plan_for_unknown_user_returns_404(users_client):
    response = users_client.get("/api/users/999999/energy-plan")

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


def test_energy_plan_returns_400_when_target_is_not_positive(users_client):
    # BMR 389, TDEE 389 * 1.2 = 466.8, hedef 466.8 - 500 < 0
    profile = {
        "age": 100,
        "sex": "female",
        "weight_kg": 30,
        "height_cm": 120,
        "activity_level": "sedentary",
        "goal": "lose",
    }
    user_id = users_client.post("/api/users", json=profile).json()["id"]

    response = users_client.get(f"/api/users/{user_id}/energy-plan")

    assert response.status_code == 400
    assert "enerji planı hesaplanamadı" in response.json()["detail"]


def test_openapi_documents_error_responses(users_client):
    paths = users_client.get("/openapi.json").json()["paths"]

    assert "400" in paths["/api/users"]["post"]["responses"]
    for path, method in [
        ("/api/users/{user_id}", "get"),
        ("/api/users/{user_id}", "put"),
        ("/api/users/{user_id}/energy-plan", "get"),
    ]:
        assert {"400", "404"} <= paths[path][method]["responses"].keys()
