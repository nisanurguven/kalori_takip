"""Öğün kayıtlarından günlük ve haftalık toplamlar."""

import datetime as dt

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.models import Food, MealEntry

WEEK_DAYS = 7
MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")
NUTRIENTS = ("kcal", "protein_g", "carbs_g", "fat_g")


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


def daily_totals(db: Session, user_id: int, day: dt.date) -> dict:
    """Günün kalori ve makro toplamlarını, öğün bazında dökümünü ve kayıt sayısını döndürür.

    Öğün girilmeyen günde tüm değerler 0'dır; dökümde dört öğün tipi her zaman bulunur.
    """
    # Besin değerleri 100 g içindir.
    rows = db.execute(
        select(
            MealEntry.meal_type,
            func.count(MealEntry.id),
            *(func.sum(getattr(Food, name) * MealEntry.grams / 100) for name in NUTRIENTS),
        )
        .join(Food, MealEntry.food_id == Food.id)
        .where(MealEntry.user_id == user_id, MealEntry.date == day)
        .group_by(MealEntry.meal_type)
    ).all()
    sums = {meal_type: values for meal_type, _, *values in rows}
    no_meal = [0.0] * len(NUTRIENTS)
    return {
        # Yuvarlama en sonda yapılır; günlük toplam yuvarlanmış öğünlerden hesaplanmaz.
        "consumed": _rounded([sum(column) for column in zip(no_meal, *sums.values(), strict=True)]),
        "by_meal": {kind: _rounded(sums.get(kind, no_meal)) for kind in MEAL_TYPES},
        "meal_count": sum(count for _, count, *_ in rows),
    }


def _rounded(values: list[float]) -> dict[str, float]:
    return {name: round(value, 1) for name, value in zip(NUTRIENTS, values, strict=True)}
