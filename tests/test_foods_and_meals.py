import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app
from src.models import Food, User

SOUP = {
    "id": 1,
    "name": "Mercimek çorbası",
    "kcal": 78.53,
    "protein_g": 4.17,
    "carbs_g": 8.75,
    "fat_g": 2.28,
}


@pytest.fixture
def foods_client(client):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all([Food(**SOUP), Food(**{**SOUP, "id": 2, "name": "İğde"})])
        for uid in (1, 2):
            db.add(
                User(
                    id=uid,
                    age=30,
                    sex="female",
                    weight_kg=60,
                    height_cm=165,
                    activity_level="moderate",
                    goal="maintain",
                )
            )
        db.commit()
        app.dependency_overrides[get_db] = lambda: db
        try:
            yield client
        finally:
            del app.dependency_overrides[get_db]
    engine.dispose()


@pytest.mark.parametrize("query", ["MERCİMEK", "mercimek", " MERCIMEK ", "corbasi", "ÇORBASI"])
def test_search_turkish(foods_client, query):
    result = foods_client.get("/api/foods", params={"q": query})
    assert result.status_code == 200
    assert result.json() == [SOUP]


def test_search_dotted_i_and_soft_g(foods_client):
    assert foods_client.get("/api/foods?q=igde").json()[0]["name"] == "İğde"


@pytest.mark.parametrize("query", ["bilinmeyen", "%", "_"])
def test_no_matches(foods_client, query):
    result = foods_client.get("/api/foods", params={"q": query})
    assert result.status_code == 200
    assert result.json() == []


@pytest.mark.parametrize("params", [{}, {"q": ""}, {"q": "  "}])
def test_invalid_query(foods_client, params):
    assert foods_client.get("/api/foods", params=params).status_code == 400


def test_food_detail(foods_client):
    result = foods_client.get("/api/foods/1")
    assert result.status_code == 200
    assert result.json() == SOUP


def test_missing_food(foods_client):
    result = foods_client.get("/api/foods/999")
    assert result.status_code == 404
    assert result.json() == {"detail": "Besin bulunamadı."}


@pytest.mark.parametrize("food_id", ["abc", 0, 2**63])
def test_invalid_food_id(foods_client, food_id):
    assert foods_client.get(f"/api/foods/{food_id}").status_code == 400


MEAL = {"user_id": 1, "food_id": 1, "grams": 125.5, "meal_type": "lunch", "date": "2026-12-27"}
DAY = {"user_id": 1, "date": MEAL["date"]}


def test_meal_flow(foods_client):
    result = foods_client.post("/api/meals", json=MEAL)
    assert result.status_code == 201
    entry = result.json()
    assert entry == {**MEAL, "id": entry["id"], "food": SOUP}
    for other in ({"user_id": 2}, {"date": "2026-12-26"}):
        assert foods_client.post("/api/meals", json=MEAL | other).status_code == 201
    result = foods_client.get("/api/meals", params=DAY)
    assert result.status_code == 200
    assert result.json() == [entry]
    path = f"/api/meals/{entry['id']}"
    deleted = foods_client.delete(path)
    assert deleted.status_code == 204 and not deleted.content
    assert foods_client.get("/api/meals", params=DAY).json() == []
    assert foods_client.delete(path).status_code == 404


def test_grouped_meals(foods_client):
    for kind in ("breakfast", "lunch", "dinner", "snack"):
        payload = MEAL | {"meal_type": kind, "grams": 2000}
        assert foods_client.post("/api/meals", json=payload).status_code == 201
    groups = foods_client.get("/api/meals", params=DAY | {"grouped": True}).json()
    assert list(groups) == ["breakfast", "lunch", "dinner", "snack"]
    for kind, entries in groups.items():
        assert [item["meal_type"] for item in entries] == [kind]


@pytest.mark.parametrize(
    "change",
    [
        {"grams": 0},
        {"grams": -1},
        {"grams": 2000.1},
        {"grams": True},
        {"grams": "NaN"},
        {"food_id": 2**63},
        {"user_id": 0},
        {"meal_type": "other"},
        {"date": "2026-02-29"},
        {"date": 0},
    ],
)
def test_invalid_meal(foods_client, change):
    assert foods_client.post("/api/meals", json=MEAL | change).status_code == 400
    assert foods_client.get("/api/meals", params=DAY).json() == []


@pytest.mark.parametrize("field", ["user_id", "food_id"])
def test_unknown_owner_or_food(foods_client, field):
    result = foods_client.post("/api/meals", json=MEAL | {field: 999})
    assert result.status_code == 404


def test_invalid_list_and_delete(foods_client):
    assert foods_client.get("/api/meals", params=DAY | {"user_id": 999}).status_code == 404
    assert foods_client.get("/api/meals", params=DAY | {"date": "x"}).status_code == 400
    assert foods_client.get("/api/meals").status_code == 400
    assert foods_client.delete("/api/meals/abc").status_code == 400
