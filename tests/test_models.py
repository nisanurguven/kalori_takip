import datetime as dt

import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from src.database import Base
from src.models import Food, MealEntry, User


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def make_user() -> User:
    return User(
        age=25,
        sex="female",
        weight_kg=60,
        height_cm=165,
        activity_level="moderate",
        goal="maintain",
    )


def make_food(name: str = "Elma") -> Food:
    return Food(name=name, kcal=52, protein_g=0.3, carbs_g=13.8, fat_g=0.2)


def make_meal(**owners) -> MealEntry:
    return MealEntry(grams=150, meal_type="snack", date=dt.date(2026, 12, 26), **owners)


def test_tables_are_created(db):
    assert set(inspect(db.get_bind()).get_table_names()) == {"users", "foods", "meal_entries"}


def test_user_is_saved_and_read(db):
    db.add(make_user())
    db.commit()
    db.expire_all()

    user = db.scalars(select(User)).one()

    assert user.id is not None
    assert (user.age, user.sex, user.weight_kg, user.height_cm) == (25, "female", 60, 165)
    assert (user.activity_level, user.goal) == ("moderate", "maintain")
    assert isinstance(user.created_at, dt.datetime)


def test_food_is_saved_and_read(db):
    db.add(make_food())
    db.commit()
    db.expire_all()

    food = db.scalars(select(Food)).one()

    assert food.id is not None
    assert food.name == "Elma"
    assert (food.kcal, food.protein_g, food.carbs_g, food.fat_g) == (52, 0.3, 13.8, 0.2)


def test_meal_entry_is_saved_and_relationships_work(db):
    user, food = make_user(), make_food()
    db.add(make_meal(user=user, food=food))
    db.commit()
    db.expire_all()

    meal = db.scalars(select(MealEntry)).one()

    assert (meal.user_id, meal.food_id) == (user.id, food.id)
    assert (meal.grams, meal.meal_type, meal.date) == (150, "snack", dt.date(2026, 12, 26))
    assert meal.user is user
    assert meal.food is food
    assert user.meal_entries == [meal]
    assert food.meal_entries == [meal]


def test_duplicate_food_name_is_rejected(db):
    db.add_all([make_food("Elma"), make_food("Elma")])

    with pytest.raises(IntegrityError, match="UNIQUE constraint failed: foods.name"):
        db.commit()


def test_meal_entry_with_unknown_user_is_rejected(db):
    food = make_food()
    db.add(food)
    db.commit()
    db.add(make_meal(user_id=999, food_id=food.id))

    with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
        db.commit()


def test_health_still_returns_200_with_database(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
