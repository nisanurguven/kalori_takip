import unicodedata
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Food

router = APIRouter(prefix="/api/foods", tags=["foods"])
DbSession = Annotated[Session, Depends(get_db)]


class FoodOut(BaseModel):
    id: int
    name: str
    kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float


def _search_key(value: str) -> str:
    folded = unicodedata.normalize("NFD", value.casefold().replace("ı", "i"))
    return "".join(char for char in folded if not unicodedata.combining(char)).strip()


@router.get("", response_model=list[FoodOut])
def search_foods(db: DbSession, q: Annotated[str, Query(min_length=1)]) -> list[Food]:
    query = _search_key(q)
    if not query:
        raise HTTPException(status_code=400, detail="Arama metni boş olamaz.")
    foods = db.scalars(select(Food).order_by(Food.name))
    return [food for food in foods if query in _search_key(food.name)]


@router.get("/{food_id}", response_model=FoodOut)
def get_food(food_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: DbSession) -> Food:
    food = db.get(Food, food_id)
    if food is None:
        raise HTTPException(status_code=404, detail="Besin bulunamadı.")
    return food
