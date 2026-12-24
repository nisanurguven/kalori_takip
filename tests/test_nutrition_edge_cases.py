"""src/services/nutrition.py için uç durum testleri. Beklenen değerler elle hesaplanmıştır."""

import pytest

from src.services.nutrition import (
    ACTIVITY_MULTIPLIERS,
    GOAL_ADJUSTMENTS,
    build_energy_plan,
    calculate_bmr,
    calculate_macros,
    calculate_target_calories,
    calculate_tdee,
)

POSITIVE_ERROR = "0'dan büyük olmalıdır"
NON_NUMERIC_VALUES = [True, False, "60", "", None, [60]]

# --- Sınır yaş, kilo ve boy değerleri ---


@pytest.mark.parametrize(
    ("weight_kg", "height_cm", "age", "sex", "expected"),
    [
        # 10*30 + 6.25*120 - 5*15 + 5 = 300 + 750 - 75 + 5 = 980
        (30, 120, 15, "male", 980),
        # 10*30 + 6.25*120 - 5*18 - 161 = 300 + 750 - 90 - 161 = 799
        (30, 120, 18, "female", 799),
        # 10*30 + 6.25*120 - 5*100 - 161 = 300 + 750 - 500 - 161 = 389
        (30, 120, 100, "female", 389),
        # 10*30 + 6.25*250 - 5*100 - 161 = 300 + 1562.5 - 500 - 161 = 1201.5
        (30, 250, 100, "female", 1201.5),
        # 10*300 + 6.25*120 - 5*18 + 5 = 3000 + 750 - 90 + 5 = 3665
        (300, 120, 18, "male", 3665),
        # 10*300 + 6.25*250 - 5*15 - 161 = 3000 + 1562.5 - 75 - 161 = 4326.5
        (300, 250, 15, "female", 4326.5),
        # 10*300 + 6.25*250 - 5*100 + 5 = 3000 + 1562.5 - 500 + 5 = 4067.5
        (300, 250, 100, "male", 4067.5),
    ],
)
def test_bmr_boundary_values(weight_kg, height_cm, age, sex, expected):
    assert calculate_bmr(weight_kg, height_cm, age, sex) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("profile", "expected"),
    [
        (
            # BMR = 980, TDEE = 980 * 1.55 = 1519, hedef = 1519 - 500 = 1019
            # protein: 1019 * 0.25 / 4 = 63.6875 -> 63.7
            # karbonhidrat: 1019 * 0.50 / 4 = 127.375 -> 127.4
            # yağ: 1019 * 0.25 / 9 = 28.306 -> 28.3
            (30, 120, 15, "male", "moderate", "lose"),
            (980.0, 1519.0, 1019.0, 63.7, 127.4, 28.3),
        ),
        (
            # BMR = 799, TDEE = 799 * 1.375 = 1098.625, hedef = 1098.625 - 500 = 598.625
            # protein: 598.625 * 0.25 / 4 = 37.414 -> 37.4
            # karbonhidrat: 598.625 * 0.50 / 4 = 74.828 -> 74.8
            # yağ: 598.625 * 0.25 / 9 = 16.628 -> 16.6
            (30, 120, 18, "female", "light", "lose"),
            (799.0, 1098.6, 598.6, 37.4, 74.8, 16.6),
        ),
        (
            # BMR = 389, TDEE = 389 * 1.375 = 534.875, hedef = 534.875
            # protein: 534.875 * 0.25 / 4 = 33.430 -> 33.4
            # karbonhidrat: 534.875 * 0.50 / 4 = 66.859 -> 66.9
            # yağ: 534.875 * 0.25 / 9 = 14.858 -> 14.9
            (30, 120, 100, "female", "light", "maintain"),
            (389.0, 534.9, 534.9, 33.4, 66.9, 14.9),
        ),
        (
            # BMR = 4067.5, TDEE = 4067.5 * 1.725 = 7016.4375, hedef = 7016.4375 + 300 = 7316.4375
            # protein: 7316.4375 * 0.25 / 4 = 457.277 -> 457.3
            # karbonhidrat: 7316.4375 * 0.50 / 4 = 914.555 -> 914.6
            # yağ: 7316.4375 * 0.25 / 9 = 203.234 -> 203.2
            (300, 250, 100, "male", "active", "gain"),
            (4067.5, 7016.4, 7316.4, 457.3, 914.6, 203.2),
        ),
    ],
)
def test_energy_plan_boundary_profiles(profile, expected):
    keys = ("bmr", "tdee", "target_kcal", "protein_g", "carbs_g", "fat_g")
    assert build_energy_plan(*profile) == dict(zip(keys, expected, strict=True))


# --- Hedef kalori veya BMR 0 ya da altına düşerse ---


@pytest.mark.parametrize(
    "tdee",
    [
        500,  # 500 - 500 = 0
        499.5,  # 499.5 - 500 = -0.5
        1,  # 1 - 500 = -499
    ],
)
def test_target_calories_rejects_non_positive_result(tdee):
    with pytest.raises(ValueError, match="Geçersiz hedef kalori"):
        calculate_target_calories(tdee, "lose")


def test_target_calories_accepts_just_above_zero():
    # 500.5 - 500 = 0.5
    assert calculate_target_calories(500.5, "lose") == pytest.approx(0.5)


def test_energy_plan_rejects_non_positive_target():
    # BMR = 389, TDEE = 389 * 1.2 = 466.8, hedef = 466.8 - 500 = -33.2
    with pytest.raises(ValueError, match="Geçersiz hedef kalori"):
        build_energy_plan(30, 120, 100, "female", "sedentary", "lose")


def test_energy_plan_rejects_negative_bmr():
    # 10*10 + 6.25*60 - 5*100 - 161 = 100 + 375 - 500 - 161 = -186
    with pytest.raises(ValueError, match="Geçersiz BMR"):
        build_energy_plan(10, 60, 100, "female", "sedentary", "maintain")


# --- Geçersiz sayısal girdiler ---


@pytest.mark.parametrize("value", NON_NUMERIC_VALUES)
@pytest.mark.parametrize(
    ("field", "label"), [("weight_kg", "kilo"), ("height_cm", "boy"), ("age", "yaş")]
)
def test_bmr_rejects_non_numeric_values(field, label, value):
    profile = {"weight_kg": 60, "height_cm": 165, "age": 25, "sex": "female", field: value}
    with pytest.raises(ValueError, match=f"Geçersiz {label}.*{POSITIVE_ERROR}"):
        calculate_bmr(**profile)


def test_bmr_rejects_zero_height():
    with pytest.raises(ValueError, match="Geçersiz boy"):
        calculate_bmr(60, 0, 25, "female")


@pytest.mark.parametrize("value", [0, -1, -0.1, *NON_NUMERIC_VALUES])
@pytest.mark.parametrize(
    ("function", "args"),
    [
        (calculate_tdee, ("moderate",)),
        (calculate_target_calories, ("gain",)),
        (calculate_macros, ()),
    ],
)
def test_energy_functions_reject_invalid_numbers(function, args, value):
    with pytest.raises(ValueError, match=POSITIVE_ERROR):
        function(value, *args)


# --- Yuvarlama ve pozitif makrolar ---


@pytest.mark.parametrize(
    ("target_kcal", "protein_g", "carbs_g", "fat_g"),
    [
        # 1001/16 = 62.5625 -> 62.6 | 1001/8 = 125.125 -> 125.1 | 1001/36 = 27.806 -> 27.8
        (1001, 62.6, 125.1, 27.8),
        # Tam yarım, çifte yuvarlanır: 500/16 = 31.25 -> 31.2 | 62.5 | 500/36 = 13.889 -> 13.9
        (500, 31.2, 62.5, 13.9),
        # Tam yarım, çifte yuvarlanır: 492/16 = 30.75 -> 30.8 | 61.5 | 492/36 = 13.667 -> 13.7
        (492, 30.8, 61.5, 13.7),
    ],
)
def test_macros_round_to_one_decimal(target_kcal, protein_g, carbs_g, fat_g):
    assert calculate_macros(target_kcal) == {
        "protein_g": protein_g,
        "carbs_g": carbs_g,
        "fat_g": fat_g,
    }


@pytest.mark.parametrize("goal", GOAL_ADJUSTMENTS)
@pytest.mark.parametrize("activity_level", ACTIVITY_MULTIPLIERS)
@pytest.mark.parametrize(
    ("weight_kg", "height_cm", "age", "sex"),
    [(30, 120, 18, "female"), (30, 120, 15, "male"), (300, 250, 100, "male")],
)
def test_energy_plan_values_positive_and_rounded(
    weight_kg, height_cm, age, sex, activity_level, goal
):
    plan = build_energy_plan(weight_kg, height_cm, age, sex, activity_level, goal)
    for name, value in plan.items():
        assert value > 0, name
        assert value == round(value, 1), name
