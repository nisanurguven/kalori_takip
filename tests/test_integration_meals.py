"""Öğün akışının uçtan uca testleri: profil, besin arama, öğün ve özet birlikte çalışır."""

import pytest

DAY = "2026-12-28"
PROFILE = {
    "age": 25,
    "sex": "female",
    "weight_kg": 60,
    "height_cm": 165,
    "activity_level": "moderate",
    "goal": "maintain",
}


@pytest.fixture
def user_id(integration_client):
    response = integration_client.post("/api/users", json=PROFILE)
    assert response.status_code == 201
    return response.json()["id"]


def _find_food(client, query, name):
    response = client.get("/api/foods", params={"q": query})
    assert response.status_code == 200
    return next(food for food in response.json() if food["name"] == name)


def _add_meal(client, user_id, food, grams, meal_type, date=DAY):
    response = client.post(
        "/api/meals",
        json={
            "user_id": user_id,
            "food_id": food["id"],
            "grams": grams,
            "meal_type": meal_type,
            "date": date,
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def _list_meals(client, user_id, date=DAY):
    response = client.get("/api/meals", params={"user_id": user_id, "date": date})
    assert response.status_code == 200
    return response.json()


def _weekly(client, user_id):
    response = client.get("/api/summary/weekly", params={"user_id": user_id, "date": DAY})
    assert response.status_code == 200
    return response.json()


def _daily(client, user_id):
    response = client.get("/api/summary/daily", params={"user_id": user_id, "date": DAY})
    assert response.status_code == 200
    return response.json()


def test_search_add_list_and_delete_meal(integration_client, user_id):
    soup = _find_food(integration_client, "MERCIMEK", "Mercimek çorbası")
    manti = _find_food(integration_client, "manti", "Yoğurtlu mantı (Kayseri)")

    soup_id = _add_meal(integration_client, user_id, soup, 200, "lunch")
    manti_id = _add_meal(integration_client, user_id, manti, 150, "dinner")

    meals = _list_meals(integration_client, user_id)
    assert [(m["id"], m["food"], m["grams"], m["meal_type"]) for m in meals] == [
        (soup_id, soup, 200, "lunch"),
        (manti_id, manti, 150, "dinner"),
    ]

    assert integration_client.delete(f"/api/meals/{soup_id}").status_code == 204
    assert [m["id"] for m in _list_meals(integration_client, user_id)] == [manti_id]


def test_weekly_summary_follows_meals_and_profile(integration_client, user_id):
    soup = _find_food(integration_client, "mercimek", "Mercimek çorbası")
    _add_meal(integration_client, user_id, soup, 100, "lunch", date="2026-12-27")
    meal_id = _add_meal(integration_client, user_id, soup, 250, "dinner")

    summary = _weekly(integration_client, user_id)
    assert len(summary["days"]) == 7
    assert summary["target_kcal"] == 2085.1
    totals = {day["date"]: day["kcal"] for day in summary["days"]}
    assert totals["2026-12-27"] == pytest.approx(soup["kcal"], abs=0.06)
    assert totals[DAY] == pytest.approx(soup["kcal"] * 2.5, abs=0.06)

    assert integration_client.delete(f"/api/meals/{meal_id}").status_code == 204
    profile = {**PROFILE, "goal": "lose"}
    assert integration_client.put(f"/api/users/{user_id}", json=profile).status_code == 200

    summary = _weekly(integration_client, user_id)
    assert summary["target_kcal"] == 1585.1
    assert summary["days"][-1] == {"date": DAY, "kcal": 0}


def test_daily_summary_follows_meals(integration_client, user_id):
    soup = _find_food(integration_client, "mercimek", "Mercimek çorbası")
    manti = _find_food(integration_client, "manti", "Yoğurtlu mantı (Kayseri)")
    soup_id = _add_meal(integration_client, user_id, soup, 200, "lunch")
    manti_id = _add_meal(integration_client, user_id, manti, 150, "dinner")
    _add_meal(integration_client, user_id, soup, 100, "dinner", date="2026-12-27")

    summary = _daily(integration_client, user_id)
    assert summary["target_kcal"] == 2085.1
    assert summary["meal_count"] == 2
    for field in ("kcal", "protein_g", "carbs_g", "fat_g"):
        expected = soup[field] * 2 + manti[field] * 1.5
        assert summary["consumed"][field] == pytest.approx(expected, abs=0.06)
    remaining = 2085.1 - summary["consumed"]["kcal"]
    assert summary["remaining_kcal"] == pytest.approx(remaining, abs=0.06)

    for meal_id in (soup_id, manti_id):
        assert integration_client.delete(f"/api/meals/{meal_id}").status_code == 204

    summary = _daily(integration_client, user_id)
    assert summary["meal_count"] == 0
    assert summary["consumed"] == {"kcal": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}
    assert summary["remaining_kcal"] == 2085.1


def test_meals_are_separate_for_each_user(integration_client, user_id):
    other_id = integration_client.post("/api/users", json=PROFILE).json()["id"]
    soup = _find_food(integration_client, "mercimek", "Mercimek çorbası")

    _add_meal(integration_client, user_id, soup, 100, "lunch")

    assert len(_list_meals(integration_client, user_id)) == 1
    assert _list_meals(integration_client, other_id) == []


def test_rejected_meal_is_not_saved(integration_client, user_id):
    soup = _find_food(integration_client, "mercimek", "Mercimek çorbası")
    meal = {
        "user_id": user_id,
        "food_id": soup["id"],
        "grams": 100,
        "meal_type": "lunch",
        "date": DAY,
    }

    for change, status in [({"grams": -5}, 400), ({"food_id": 999999}, 404)]:
        response = integration_client.post("/api/meals", json={**meal, **change})
        assert response.status_code == status
        assert response.json()["detail"]

    assert _list_meals(integration_client, user_id) == []
