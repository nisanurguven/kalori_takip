"""src/services/nutrition.py için birim testler. Beklenen değerler elle hesaplanmıştır."""

import pytest

from src.services.nutrition import (
    build_energy_plan,
    calculate_bmr,
    calculate_macros,
    calculate_target_calories,
    calculate_tdee,
)

# --- BMR ---


def test_bmr_female_prd_example():
    # PRD örneği: kadın, 25 yaş, 60 kg, 165 cm
    # 10*60 + 6.25*165 - 5*25 - 161 = 600 + 1031.25 - 125 - 161 = 1345.25
    assert calculate_bmr(60, 165, 25, "female") == pytest.approx(1345.25)


def test_bmr_male():
    # Erkek, 30 yaş, 80 kg, 180 cm
    # 10*80 + 6.25*180 - 5*30 + 5 = 800 + 1125 - 150 + 5 = 1780
    assert calculate_bmr(80, 180, 30, "male") == pytest.approx(1780)


# --- TDEE ---


def test_tdee_prd_example_moderate():
    # 1345.25 * 1.55 = 2085.1375 (PRD: ~2085 kcal)
    assert calculate_tdee(1345.25, "moderate") == pytest.approx(2085.1375)


@pytest.mark.parametrize(
    ("activity_level", "expected"),
    [
        ("sedentary", 2136.0),  # 1780 * 1.2
        ("light", 2447.5),  # 1780 * 1.375
        ("moderate", 2759.0),  # 1780 * 1.55
        ("active", 3070.5),  # 1780 * 1.725
        ("very_active", 3382.0),  # 1780 * 1.9
    ],
)
def test_tdee_activity_multipliers(activity_level, expected):
    assert calculate_tdee(1780, activity_level) == pytest.approx(expected)


# --- Hedef kalori ---


@pytest.mark.parametrize(
    ("goal", "expected"),
    [
        ("lose", 1500),  # 2000 - 500
        ("maintain", 2000),  # 2000 + 0
        ("gain", 2300),  # 2000 + 300
    ],
)
def test_target_calories(goal, expected):
    assert calculate_target_calories(2000, goal) == pytest.approx(expected)


# --- Makrolar ---


def test_macros_2000_kcal():
    # protein: 2000 * 0.25 / 4 = 125
    # karbonhidrat: 2000 * 0.50 / 4 = 250
    # yağ: 2000 * 0.25 / 9 = 55.555... -> 55.6
    assert calculate_macros(2000) == {"protein_g": 125.0, "carbs_g": 250.0, "fat_g": 55.6}


# --- Enerji planı ---


def test_energy_plan_prd_example():
    # BMR = 1345.25 -> round(.., 1) = 1345.2 (Python round, yarımda çifte yuvarlar)
    # TDEE = 1345.25 * 1.55 = 2085.1375 -> 2085.1
    # hedef (maintain) = 2085.1375 -> 2085.1
    # protein: 2085.1375 * 0.25 / 4 = 130.32 -> 130.3
    # karbonhidrat: 2085.1375 * 0.50 / 4 = 260.64 -> 260.6
    # yağ: 2085.1375 * 0.25 / 9 = 57.92 -> 57.9
    plan = build_energy_plan(
        weight_kg=60, height_cm=165, age=25, sex="female",
        activity_level="moderate", goal="maintain",
    )
    assert plan == {
        "bmr": 1345.2,
        "tdee": 2085.1,
        "target_kcal": 2085.1,
        "protein_g": 130.3,
        "carbs_g": 260.6,
        "fat_g": 57.9,
    }


def test_energy_plan_male_active_lose():
    # BMR = 1780, TDEE = 1780 * 1.725 = 3070.5, hedef = 3070.5 - 500 = 2570.5
    # protein: 2570.5 * 0.25 / 4 = 160.656 -> 160.7
    # karbonhidrat: 2570.5 * 0.50 / 4 = 321.3125 -> 321.3
    # yağ: 2570.5 * 0.25 / 9 = 71.403 -> 71.4
    plan = build_energy_plan(80, 180, 30, "male", "active", "lose")
    assert plan == {
        "bmr": 1780.0,
        "tdee": 3070.5,
        "target_kcal": 2570.5,
        "protein_g": 160.7,
        "carbs_g": 321.3,
        "fat_g": 71.4,
    }


def test_energy_plan_is_flat_dict():
    plan = build_energy_plan(60, 165, 25, "female", "light", "gain")
    assert set(plan) == {"bmr", "tdee", "target_kcal", "protein_g", "carbs_g", "fat_g"}
    assert all(isinstance(value, float) for value in plan.values())


# --- Geçersiz girdiler ---


@pytest.mark.parametrize(
    ("weight_kg", "height_cm", "age"),
    [(-60, 165, 25), (0, 165, 25), (60, -165, 25), (60, 165, -25), (60, 165, 0)],
)
def test_bmr_rejects_non_positive_values(weight_kg, height_cm, age):
    with pytest.raises(ValueError, match="0'dan büyük olmalıdır"):
        calculate_bmr(weight_kg, height_cm, age, "female")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize(
    ("field", "label"), [("weight_kg", "kilo"), ("height_cm", "boy"), ("age", "yaş")]
)
def test_bmr_rejects_nan_and_infinite_values(field, label, value):
    profile = {"weight_kg": 60, "height_cm": 165, "age": 25, "sex": "female", field: value}
    with pytest.raises(ValueError, match=f"Geçersiz {label}"):
        calculate_bmr(**profile)


def test_bmr_rejects_unknown_sex():
    with pytest.raises(ValueError, match="Geçersiz cinsiyet"):
        calculate_bmr(60, 165, 25, "kadın")


def test_tdee_rejects_unknown_activity_level():
    with pytest.raises(ValueError, match="Geçersiz aktivite düzeyi"):
        calculate_tdee(1500, "extreme")


def test_target_calories_rejects_unknown_goal():
    with pytest.raises(ValueError, match="Geçersiz hedef"):
        calculate_target_calories(2000, "bulk")


def test_energy_plan_rejects_invalid_input():
    with pytest.raises(ValueError):
        build_energy_plan(60, 165, 25, "female", "moderate", "unknown")
