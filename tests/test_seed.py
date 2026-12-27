import json
import math

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from src.database import Base
from src.models import Food
from src.seed import FOODS_PATH, seed_foods


def test_food_data():
    foods = json.loads(FOODS_PATH.read_text(encoding="utf-8"))
    by_name = {food["name"]: food for food in foods}
    assert len(by_name) == len(foods) >= 100
    for food in foods:
        assert food["name"].strip()
        for field in ("kcal", "protein_g", "carbs_g", "fat_g"):
            value = food[field]
            assert math.isfinite(value) and value >= 0
            if "recipe_g" in food:
                total = sum(by_name[name][field] * g for name, g in food["recipe_g"].items())
                assert value == pytest.approx(total / food["yield_g"], abs=0.0051)
            else:
                assert food["source"].startswith("https://turkomp.tarimorman.gov.tr/food-")


def test_seed_restores_missing_food_without_duplicates():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed_foods(db)
        db.commit()
        original = dict(db.execute(select(Food.name, Food.id)).all())
        assert len(original) == len(json.loads(FOODS_PATH.read_text(encoding="utf-8")))
        db.delete(db.get(Food, original.pop("Menemen")))
        db.commit()
        seed_foods(db)
        db.commit()
        current = dict(db.execute(select(Food.name, Food.id)).all())
        assert current.keys() == original.keys() | {"Menemen"}
        assert original.items() <= current.items()
    engine.dispose()
