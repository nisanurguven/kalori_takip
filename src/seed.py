import json
from pathlib import Path

from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from src.models import Food

FOODS_PATH = Path(__file__).resolve().parents[1] / "data" / "foods.json"


def seed_foods(db: Session) -> None:
    foods = json.loads(FOODS_PATH.read_text(encoding="utf-8"))
    fields = ("name", "kcal", "protein_g", "carbs_g", "fat_g")
    rows = [{key: food[key] for key in fields} for food in foods]
    statement = insert(Food).on_conflict_do_nothing(index_elements=[Food.name])
    db.execute(statement, rows)
