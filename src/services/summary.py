"""Öğün kayıtlarından günlük kalori toplamları."""

import datetime as dt

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.models import Food, MealEntry

WEEK_DAYS = 7


def weekly_calorie_totals(db: Session, user_id: int, end: dt.date) -> list[dict]:
    """Bitiş günü dahil son 7 günün kalori toplamlarını eski günden yeniye döndürür.

    Öğün girilmeyen günler 0 kcal olarak listelenir; grafik her zaman 7 çubuk çizer.
    """
    start = end - dt.timedelta(days=WEEK_DAYS - 1)
    # Besin değerleri 100 g içindir.
    rows = db.execute(
        select(MealEntry.date, func.sum(Food.kcal * MealEntry.grams / 100))
        .join(Food, MealEntry.food_id == Food.id)
        .where(MealEntry.user_id == user_id, MealEntry.date.between(start, end))
        .group_by(MealEntry.date)
    ).all()
    totals = dict(rows)
    days = [start + dt.timedelta(days=offset) for offset in range(WEEK_DAYS)]
    return [{"date": day, "kcal": round(totals.get(day, 0.0), 1)} for day in days]
