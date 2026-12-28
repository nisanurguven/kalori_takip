import datetime as dt
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import Food, MealEntry, User
from src.services.nutrition import build_energy_plan

router = APIRouter(prefix="/api/summary", tags=["summary"])

# SQLite 64 bitten büyük tam sayıda OverflowError verir; sınır olmazsa yanıt 500 olur.
MAX_ID = 2**63 - 1
WEEK_DAYS = 7

DbSession = Annotated[Session, Depends(get_db)]


class DayTotal(BaseModel):
    date: dt.date
    kcal: float


class WeeklySummaryOut(BaseModel):
    user_id: int
    start_date: dt.date
    end_date: dt.date
    target_kcal: float
    days: list[DayTotal]


class ErrorOut(BaseModel):
    detail: str


RESPONSES: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorOut, "description": "Geçersiz girdi"},
    404: {"model": ErrorOut, "description": "Kullanıcı bulunamadı"},
}


@router.get("/weekly", response_model=WeeklySummaryOut, responses=RESPONSES)
def get_weekly_summary(
    db: DbSession,
    user_id: Annotated[int, Query(ge=1, le=MAX_ID)],
    end_date: Annotated[dt.date | None, Query(alias="date")] = None,
) -> dict[str, Any]:
    """Bitiş günü dahil son 7 günün günlük kalori toplamlarını döndürür.

    Öğün girilmeyen günler 0 kcal olarak listelenir; grafik her zaman 7 çubuk çizer.
    """
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")

    end = end_date or dt.date.today()
    start = end - dt.timedelta(days=WEEK_DAYS - 1)

    # Besin değerleri 100 g içindir.
    rows = db.execute(
        select(MealEntry.date, func.sum(Food.kcal * MealEntry.grams / 100))
        .join(Food, MealEntry.food_id == Food.id)
        .where(MealEntry.user_id == user_id, MealEntry.date.between(start, end))
        .group_by(MealEntry.date)
    ).all()
    totals = dict(rows)

    plan = build_energy_plan(
        weight_kg=user.weight_kg,
        height_cm=user.height_cm,
        age=user.age,
        sex=user.sex,
        activity_level=user.activity_level,
        goal=user.goal,
    )
    days = [start + dt.timedelta(days=offset) for offset in range(WEEK_DAYS)]
    return {
        "user_id": user_id,
        "start_date": start,
        "end_date": end,
        "target_kcal": plan["target_kcal"],
        "days": [{"date": day, "kcal": round(totals.get(day, 0.0), 1)} for day in days],
    }
