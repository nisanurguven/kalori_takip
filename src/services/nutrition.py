"""Enerji hesapları: BMR, TDEE, hedef kalori ve günlük makro hedefleri.

Formüller ve oranlar PRD'deki (docs/01_PRD.md) değerlerle aynıdır.
"""

import math

# Mifflin-St Jeor katsayıları
BMR_WEIGHT_FACTOR = 10.0
BMR_HEIGHT_FACTOR = 6.25
BMR_AGE_FACTOR = 5.0
BMR_SEX_OFFSET: dict[str, float] = {"male": 5.0, "female": -161.0}

# Aktivite katsayıları
ACTIVITY_MULTIPLIERS: dict[str, float] = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

# Hedefe göre günlük kalori ayarı (kcal)
GOAL_ADJUSTMENTS: dict[str, float] = {"lose": -500.0, "maintain": 0.0, "gain": 300.0}

# Makro oranları (kalorideki pay) ve enerji değerleri (kcal/g, Atwater)
PROTEIN_RATIO = 0.25
CARBS_RATIO = 0.50
FAT_RATIO = 0.25
PROTEIN_KCAL_PER_G = 4.0
CARBS_KCAL_PER_G = 4.0
FAT_KCAL_PER_G = 9.0


def _require_positive(value: float, name: str) -> None:
    """Değer 0'dan büyük ve sonlu bir sayı değilse ValueError fırlatır."""
    if isinstance(value, bool) or not isinstance(value, int | float) or value <= 0:
        raise ValueError(f"Geçersiz {name}: {value!r}. Değer 0'dan büyük olmalıdır.")
    if not math.isfinite(value):
        raise ValueError(f"Geçersiz {name}: {value!r}. Değer sonlu bir sayı olmalıdır.")


def _require_choice(value: str, options: dict[str, float], name: str) -> None:
    """Değer izin verilen seçeneklerden biri değilse ValueError fırlatır."""
    if value not in options:
        allowed = ", ".join(options)
        raise ValueError(f"Geçersiz {name}: {value!r}. Şunlardan biri olmalıdır: {allowed}.")


def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Bazal metabolizma hızını (kcal/gün) Mifflin-St Jeor denklemiyle hesaplar."""
    _require_positive(weight_kg, "kilo")
    _require_positive(height_cm, "boy")
    _require_positive(age, "yaş")
    _require_choice(sex, BMR_SEX_OFFSET, "cinsiyet")
    return (
        BMR_WEIGHT_FACTOR * weight_kg
        + BMR_HEIGHT_FACTOR * height_cm
        - BMR_AGE_FACTOR * age
        + BMR_SEX_OFFSET[sex]
    )


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """Toplam günlük enerji harcamasını (BMR × aktivite katsayısı) hesaplar."""
    _require_positive(bmr, "BMR")
    _require_choice(activity_level, ACTIVITY_MULTIPLIERS, "aktivite düzeyi")
    return bmr * ACTIVITY_MULTIPLIERS[activity_level]


def calculate_target_calories(tdee: float, goal: str) -> float:
    """Hedefe göre günlük kalori hedefini hesaplar (lose -500, maintain 0, gain +300)."""
    _require_positive(tdee, "TDEE")
    _require_choice(goal, GOAL_ADJUSTMENTS, "hedef")
    target = tdee + GOAL_ADJUSTMENTS[goal]
    if target <= 0:
        raise ValueError(f"Geçersiz hedef kalori: {target!r}. Hedef kalori 0'dan büyük olmalıdır.")
    return target


def calculate_macros(target_kcal: float) -> dict[str, float]:
    """Hedef kaloriyi makrolara dağıtır ve gram değerlerini (1 ondalık) döndürür."""
    _require_positive(target_kcal, "hedef kalori")
    return {
        "protein_g": round(target_kcal * PROTEIN_RATIO / PROTEIN_KCAL_PER_G, 1),
        "carbs_g": round(target_kcal * CARBS_RATIO / CARBS_KCAL_PER_G, 1),
        "fat_g": round(target_kcal * FAT_RATIO / FAT_KCAL_PER_G, 1),
    }


def build_energy_plan(
    weight_kg: float,
    height_cm: float,
    age: int,
    sex: str,
    activity_level: str,
    goal: str,
) -> dict[str, float]:
    """Profil bilgilerinden düz bir enerji planı sözlüğü üretir.

    Anahtarlar: bmr, tdee, target_kcal, protein_g, carbs_g, fat_g.
    """
    bmr = calculate_bmr(weight_kg, height_cm, age, sex)
    tdee = calculate_tdee(bmr, activity_level)
    target_kcal = calculate_target_calories(tdee, goal)
    return {
        "bmr": round(bmr, 1),
        "tdee": round(tdee, 1),
        "target_kcal": round(target_kcal, 1),
        **calculate_macros(target_kcal),
    }
