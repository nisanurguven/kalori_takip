import logging

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from src.logging_config import register_request_logging


@pytest.fixture
def logged_client(caplog):
    app = FastAPI()
    register_request_logging(app)

    @app.get("/ok")
    def ok():
        return {"status": "ok"}

    @app.get("/missing")
    def missing():
        raise HTTPException(status_code=404, detail="yok")

    @app.get("/boom")
    def boom():
        raise RuntimeError("secret detail")

    caplog.set_level(logging.DEBUG, logger="kalori_takip")
    with TestClient(app) as test_client:
        yield test_client


def test_successful_request_is_logged_without_query_string(logged_client, caplog):
    assert logged_client.get("/ok?user_id=42").status_code == 200

    record = caplog.records[-1]
    assert record.levelno == logging.INFO
    assert "GET /ok 200" in record.getMessage()
    assert "user_id" not in caplog.text


def test_client_error_keeps_response_and_logs_warning(logged_client, caplog):
    response = logged_client.get("/missing")

    assert response.status_code == 404
    assert response.json() == {"detail": "yok"}
    assert caplog.records[-1].levelno == logging.WARNING


def test_unhandled_error_returns_500_without_leaking_details(logged_client, caplog):
    response = logged_client.get("/boom")

    assert response.status_code == 500
    assert response.json() == {"detail": "Beklenmeyen bir hata oluştu."}
    assert "RuntimeError: secret detail" in caplog.text
