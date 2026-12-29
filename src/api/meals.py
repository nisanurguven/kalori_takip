import datetime as dt
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from src.api.foods import FoodOut
from src.database import get_db
from src.models import Food, MealEntry, User

router = APIRouter(prefix="/api/meals", tags=["meals"])
DbSession = Annotated[Session, Depends(get_db)]
MAX_ID = 2**63 - 1
MealType = Literal["breakfast", "lunch", "dinner", "snack"]


def _validate_date(value: object) -> object:
    if not isinstance(value, str) or len(value) != 10 or value[4] != "-" or value[7] != "-":
        raise ValueError("Tarih YYYY-AA-GG biçiminde olmalıdır.")
    return value


MealDate = Annotated[dt.date, BeforeValidator(_validate_date)]


class MealCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: int = Field(strict=True, ge=1, le=MAX_ID)
    food_id: int = Field(strict=True, ge=1, le=MAX_ID)
    grams: float = Field(strict=True, gt=0, le=2000, allow_inf_nan=False)
    meal_type: MealType
    date: MealDate


class MealOut(BaseModel):
    id: int
    user_id: int
    food_id: int
    grams: float
    meal_type: MealType
    date: dt.date
    food: FoodOut


def _check_user(db: Session, user_id: int) -> None:
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")


@router.post("", status_code=201, response_model=MealOut)
def add_meal(payload: MealCreate, db: DbSession) -> MealEntry:
    _check_user(db, payload.user_id)
    if db.get(Food, payload.food_id) is None:
        raise HTTPException(status_code=404, detail="Besin bulunamadı.")
    entry = MealEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    return entry


@router.get("", response_model=list[MealOut] | dict[str, list[MealOut]])
def list_meals(
    db: DbSession,
    user_id: Annotated[int, Query(ge=1, le=MAX_ID)],
    date: MealDate,
    grouped: bool = False,
) -> list[MealEntry] | dict[str, list[MealEntry]]:
    _check_user(db, user_id)
    statement = (
        select(MealEntry)
        .where(MealEntry.user_id == user_id, MealEntry.date == date)
        .options(joinedload(MealEntry.food))
        .order_by(MealEntry.id)
    )
    entries = list(db.scalars(statement))
    if not grouped:
        return entries
    groups: dict[str, list[MealEntry]] = {"breakfast": [], "lunch": [], "dinner": [], "snack": []}
    for entry in entries:
        groups[entry.meal_type].append(entry)
    return groups


@router.delete("/{meal_id}", status_code=204)
def delete_meal(meal_id: Annotated[int, Path(ge=1, le=MAX_ID)], db: DbSession) -> None:
    entry = db.get(MealEntry, meal_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Öğün kaydı bulunamadı.")
    db.delete(entry)
    db.commit()
