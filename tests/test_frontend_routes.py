"""Arayüzün (src/static/tracker.js) çağırdığı API yolları uygulamada kayıtlı olmalıdır."""

import pytest

from src.main import app


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/api/users"),
        ("get", "/api/users/{user_id}"),
        ("put", "/api/users/{user_id}"),
        ("get", "/api/users/{user_id}/energy-plan"),
        ("get", "/api/foods"),
        ("get", "/api/meals"),
        ("post", "/api/meals"),
        ("delete", "/api/meals/{meal_id}"),
    ],
)
def test_frontend_route_is_registered(method, path):
    assert method in app.openapi()["paths"].get(path, {})
