import datetime as dt

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from src.database import Base, get_db
from src.main import app
from src.models import Food, MealEntry, User

END = dt.date(2026, 12, 28)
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


def add_meal(db, user, food, grams, date):
    db.add(MealEntry(user=user, food=food, grams=grams, meal_type="lunch", date=date))
    db.commit()


def get_weekly(client, user_id, date=END):
    return client.get("/api/summary/weekly", params={"user_id": user_id, "date": str(date)})


def test_weekly_summary_lists_last_seven_days_with_zeros(client, user):
    response = get_weekly(client, user.id)

    assert response.status_code == 200
    body = response.json()
    assert body["user_id"] == user.id
    assert (body["start_date"], body["end_date"]) == ("2026-12-22", "2026-12-28")
    assert body["target_kcal"] == 2085.1
    assert [day["date"] for day in body["days"]] == [f"2026-12-{day}" for day in range(22, 29)]
    assert all(day["kcal"] == 0 for day in body["days"])


def test_weekly_summary_sums_calories_per_day(client, db, user, foods):
    apple, bread = foods
    add_meal(db, user, apple, 150, END)  # 78 kcal
    add_meal(db, user, bread, 100, END)  # 265 kcal
    add_meal(db, user, bread, 50, END - dt.timedelta(days=6))  # 132,5 kcal

    days = get_weekly(client, user.id).json()["days"]

    assert days[-1] == {"date": "2026-12-28", "kcal": 343.0}
    assert days[0] == {"date": "2026-12-22", "kcal": 132.5}
    assert sum(day["kcal"] for day in days) == 475.5


def test_weekly_summary_ignores_days_outside_the_week(client, db, user, foods):
    apple, _ = foods
    add_meal(db, user, apple, 100, END - dt.timedelta(days=7))
    add_meal(db, user, apple, 100, END + dt.timedelta(days=1))

    days = get_weekly(client, user.id).json()["days"]

    assert all(day["kcal"] == 0 for day in days)


def test_weekly_summary_ignores_other_users_meals(client, db, user, foods):
    apple, _ = foods
    other = User(
        age=30, sex="male", weight_kg=80, height_cm=180, activity_level="light", goal="lose"
    )
    db.add(other)
    db.commit()
    add_meal(db, other, apple, 200, END)

    days = get_weekly(client, user.id).json()["days"]

    assert days[-1]["kcal"] == 0


def test_weekly_summary_defaults_to_today(client, user):
    response = client.get("/api/summary/weekly", params={"user_id": user.id})

    assert response.status_code == 200
    assert response.json()["end_date"] == dt.date.today().isoformat()


def test_weekly_summary_negative_target_returns_400(client, db):
    # BMR 30×10 + 120×6,25 − 100×5 − 161 = 389; ×1,2 = 466,8; −500 → hedef 0'ın altında
    user = User(
        age=100,
        sex="female",
        weight_kg=30,
        height_cm=120,
        activity_level="sedentary",
        goal="lose",
    )
    db.add(user)
    db.commit()

    response = get_weekly(client, user.id)

    assert response.status_code == 400
    assert "enerji planı hesaplanamadı" in response.json()["detail"]


def test_weekly_summary_unknown_user_returns_404(client, db):
    response = get_weekly(client, 999)

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


@pytest.mark.parametrize(
    ("params", "detail"),
    [
        ({}, "kullanıcı alanı zorunludur."),
        ({"user_id": "abc"}, "kullanıcı tam sayı olmalıdır."),
        ({"user_id": 0}, "kullanıcı en az 1 olmalıdır."),
        ({"user_id": 1, "date": "28.12.2026"}, "tarih YYYY-AA-GG biçiminde olmalıdır."),
    ],
)
def test_weekly_summary_invalid_query_returns_400(client, db, params, detail):
    response = client.get("/api/summary/weekly", params=params)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}
