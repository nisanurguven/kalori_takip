import datetime as dt

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app
from src.models import Food, MealEntry, User

DAY = dt.date(2026, 12, 28)
ZERO = {"kcal": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}
NOT_FOUND = {"detail": "Kullanıcı bulunamadı."}


@pytest.fixture
def db(client):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with Session(engine) as session:
        yield session
    app.dependency_overrides.pop(get_db, None)
    engine.dispose()


@pytest.fixture
def user(db):
    # 25 yaş, kadın, 60 kg, 165 cm, orta aktif, koru → BMR 1345,25 × 1,55 → hedef 2085,1 kcal
    user = User(
        age=25,
        sex="female",
        weight_kg=60,
        height_cm=165,
        activity_level="moderate",
        goal="maintain",
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def foods(db):
    apple = Food(name="Elma", kcal=52, protein_g=0.3, carbs_g=13.8, fat_g=0.2)
    bread = Food(name="Ekmek", kcal=265, protein_g=9, carbs_g=49, fat_g=3.2)
    db.add_all([apple, bread])
    db.commit()
    return apple, bread


def add_meal(db, user, food, grams, date, meal_type="lunch"):
    db.add(MealEntry(user=user, food=food, grams=grams, meal_type=meal_type, date=date))
    db.commit()


def get_daily(client, user_id, date=DAY):
    return client.get("/api/summary/daily", params={"user_id": user_id, "date": str(date)})


def test_daily_summary_totals_calories_and_macros(client, db, user, foods):
    apple, bread = foods
    # 200 g elma: 104 kcal, P 0,6, K 27,6, Y 0,4 · 80 g ekmek: 212 kcal, P 7,2, K 39,2, Y 2,56
    add_meal(db, user, apple, 200, DAY)
    add_meal(db, user, bread, 80, DAY)

    response = get_daily(client, user.id)

    assert response.status_code == 200
    body = response.json()
    consumed = body.pop("consumed")
    by_meal = body.pop("by_meal")
    assert body == {
        "user_id": user.id,
        "date": "2026-12-28",
        "target_kcal": 2085.1,
        "remaining_kcal": 1769.1,
        "meal_count": 2,
    }
    # Makrolar 1 ondalığa yuvarlanır.
    assert consumed == {"kcal": 316.0, "protein_g": 7.8, "carbs_g": 66.8, "fat_g": 3.0}
    assert by_meal == {"breakfast": ZERO, "lunch": consumed, "dinner": ZERO, "snack": ZERO}


def test_daily_summary_breaks_down_by_meal_type(client, db, user, foods):
    apple, bread = foods
    add_meal(db, user, bread, 80, DAY, "breakfast")
    add_meal(db, user, apple, 100, DAY, "breakfast")
    add_meal(db, user, bread, 100, DAY, "dinner")
    add_meal(db, user, apple, 200, DAY, "snack")
    add_meal(db, user, bread, 100, DAY - dt.timedelta(days=1), "lunch")

    body = get_daily(client, user.id).json()

    assert list(body["by_meal"]) == ["breakfast", "lunch", "dinner", "snack"]
    assert body["by_meal"] == {
        "breakfast": {"kcal": 264.0, "protein_g": 7.5, "carbs_g": 53.0, "fat_g": 2.8},
        "lunch": ZERO,
        "dinner": {"kcal": 265.0, "protein_g": 9.0, "carbs_g": 49.0, "fat_g": 3.2},
        "snack": {"kcal": 104.0, "protein_g": 0.6, "carbs_g": 27.6, "fat_g": 0.4},
    }
    assert body["consumed"]["kcal"] == 633.0
    assert body["meal_count"] == 4


def test_daily_summary_total_is_not_built_from_rounded_meals(client, db, user, foods):
    apple, _ = foods
    # Her öğün 0,26 kcal → 0,3; gerçek toplam 0,78 → 0,8 (yuvarlananların toplamı 0,9 olurdu).
    for meal_type in ("breakfast", "lunch", "dinner"):
        add_meal(db, user, apple, 0.5, DAY, meal_type)

    body = get_daily(client, user.id).json()

    assert body["by_meal"]["lunch"]["kcal"] == 0.3
    assert body["consumed"]["kcal"] == 0.8


def test_daily_summary_empty_day_is_zero_and_remaining_equals_target(client, user):
    response = get_daily(client, user.id)

    assert response.status_code == 200
    body = response.json()
    assert body["consumed"] == ZERO
    assert body["by_meal"] == dict.fromkeys(("breakfast", "lunch", "dinner", "snack"), ZERO)
    assert body["meal_count"] == 0
    assert body["remaining_kcal"] == body["target_kcal"] == 2085.1


def test_daily_summary_remaining_is_negative_when_target_exceeded(client, db, user, foods):
    _, bread = foods
    add_meal(db, user, bread, 1000, DAY)  # 2650 kcal

    body = get_daily(client, user.id).json()

    assert body["consumed"]["kcal"] == 2650.0
    assert body["remaining_kcal"] == -564.9


def test_daily_summary_ignores_other_days(client, db, user, foods):
    apple, bread = foods
    add_meal(db, user, apple, 100, DAY)  # 52 kcal
    add_meal(db, user, bread, 100, DAY - dt.timedelta(days=1))
    add_meal(db, user, bread, 100, DAY + dt.timedelta(days=1))

    body = get_daily(client, user.id).json()

    assert body["consumed"]["kcal"] == 52.0
    assert body["meal_count"] == 1


def test_daily_summary_ignores_other_users_meals(client, db, user, foods):
    apple, _ = foods
    other = User(
        age=30, sex="male", weight_kg=80, height_cm=180, activity_level="light", goal="lose"
    )
    db.add(other)
    db.commit()
    add_meal(db, other, apple, 200, DAY)

    body = get_daily(client, user.id).json()

    assert body["consumed"]["kcal"] == 0
    assert body["meal_count"] == 0


def test_daily_summary_defaults_to_today(client, user):
    response = client.get("/api/summary/daily", params={"user_id": user.id})

    assert response.status_code == 200
    assert response.json()["date"] == dt.date.today().isoformat()


def test_daily_summary_unknown_user_returns_404(client, db):
    response = get_daily(client, 999)

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


def test_daily_summary_impossible_energy_plan_returns_400(client, db):
    # BMR 389 × 1,2 = 466,8 kcal; "lose" ile hedef −33,2 kcal olur.
    user = User(
        age=100, sex="female", weight_kg=30, height_cm=120, activity_level="sedentary", goal="lose"
    )
    db.add(user)
    db.commit()

    response = get_daily(client, user.id)

    assert response.status_code == 400
    assert "enerji planı hesaplanamadı" in response.json()["detail"]


@pytest.mark.parametrize(
    ("params", "detail"),
    [
        ({}, "kullanıcı alanı zorunludur."),
        ({"user_id": 0}, "kullanıcı en az 1 olmalıdır."),
        ({"user_id": 2**63}, f"kullanıcı en fazla {2**63 - 1} olmalıdır."),
        ({"user_id": 1, "date": "28.12.2026"}, "tarih YYYY-AA-GG biçiminde olmalıdır."),
        ({"user_id": 1, "date": "2026-02-30"}, "tarih YYYY-AA-GG biçiminde olmalıdır."),
    ],
)
def test_daily_summary_invalid_query_returns_400(client, db, params, detail):
    response = client.get("/api/summary/daily", params=params)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}
