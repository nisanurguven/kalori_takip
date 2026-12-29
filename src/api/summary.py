import datetime as dt
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.api.meals import MealType
from src.database import get_db
from src.models import User
from src.schemas import ErrorOut
from src.services.nutrition import build_energy_plan
from src.services.summary import daily_totals, weekly_calorie_totals

router = APIRouter(prefix="/api/summary", tags=["summary"])

# SQLite 64 bitten büyük tam sayıda OverflowError verir; sınır olmazsa yanıt 500 olur.
MAX_ID = 2**63 - 1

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


class NutrientTotals(BaseModel):
    kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float


class DailySummaryOut(BaseModel):
    user_id: int
    date: dt.date
    target_kcal: float
    consumed: NutrientTotals
    by_meal: dict[MealType, NutrientTotals]
    remaining_kcal: float
    meal_count: int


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
    """Bitiş günü (varsayılan bugün) dahil son 7 günün günlük kalori toplamlarını döndürür."""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")

    days = weekly_calorie_totals(db, user_id, end_date or dt.date.today())
    try:
        plan = build_energy_plan(
            weight_kg=user.weight_kg,
            height_cm=user.height_cm,
            age=user.age,
            sex=user.sex,
            activity_level=user.activity_level,
            goal=user.goal,
        )
    except ValueError as exc:
        # Çok düşük TDEE'de "lose" hedefi 0'ın altına iner; yakalanmazsa yanıt 500 olur.
        raise HTTPException(
            status_code=400,
            detail="Bu profil için enerji planı hesaplanamadı. "
            "Lütfen profil bilgilerini ve hedefi kontrol edin.",
        ) from exc
    return {
        "user_id": user_id,
        "start_date": days[0]["date"],
        "end_date": days[-1]["date"],
        "target_kcal": plan["target_kcal"],
        "days": days,
    }


@router.get("/daily", response_model=DailySummaryOut, responses=RESPONSES)
def get_daily_summary(
    db: DbSession,
    user_id: Annotated[int, Query(ge=1, le=MAX_ID)],
    day: Annotated[dt.date | None, Query(alias="date")] = None,
) -> dict[str, Any]:
    """Günün (varsayılan bugün) toplamlarını, öğün dökümünü, hedefi ve kalanı döndürür."""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")

    try:
        plan = build_energy_plan(
            weight_kg=user.weight_kg,
            height_cm=user.height_cm,
            age=user.age,
            sex=user.sex,
            activity_level=user.activity_level,
            goal=user.goal,
        )
    except ValueError as exc:
        # Çok düşük TDEE'de "lose" hedefi 0'ın altına iner; yakalanmazsa yanıt 500 olur.
        raise HTTPException(
            status_code=400,
            detail="Bu profil için enerji planı hesaplanamadı. "
            "Lütfen profil bilgilerini ve hedefi kontrol edin.",
        ) from exc

    day = day or dt.date.today()
    totals = daily_totals(db, user_id, day)
    return {
        "user_id": user_id,
        "date": day,
        "target_kcal": plan["target_kcal"],
        "remaining_kcal": round(plan["target_kcal"] - totals["consumed"]["kcal"], 1),
        **totals,
    }
