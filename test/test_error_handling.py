import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from loguru import logger

from app.config import settings
from app.logging_config import setup_logging
from app.main import app

# Инициализация тестового клиента
client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def temp_log_file(tmp_path: Path):
    """Перенаправляет логи во временный файл на время выполнения теста"""
    # Подключение временного файла логов и восстановление исходных настроек после теста
    original_log_file = settings.log_file
    log_path = tmp_path / "test_app.log"
    settings.log_file = str(log_path)
    setup_logging()
    try:
        yield log_path
    finally:
        logger.complete()
        logger.remove()
        settings.log_file = original_log_file
        setup_logging()


def test_custom_exception_a():
    # Проверка обработки пользовательского исключения A
    response = client.get("/test/a/-5")

    assert response.status_code == 409
    assert "X-Request-ID" in response.headers
    data = response.json()
    assert data["status_code"] == 409
    assert data["error_type"] == "CustomAError"
    assert "negative" in data["message"]


def test_custom_exception_b():
    # Проверка обработки пользовательского исключения B
    response = client.get("/test/b/200")

    assert response.status_code == 404
    assert "X-Request-ID" in response.headers
    data = response.json()
    assert data["status_code"] == 404
    assert data["error_type"] == "CustomBError"
    assert "200" in data["message"]


def test_validation_error_problem_details():
    # Проверка возврата Problem Details при ошибках валидации полей
    payload = {
        "username": "al",
        "age": 15,
        "email": "not-an-email",
        "password": "weak",
    }
    response = client.post("/users/register", json=payload)

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/problem+json")
    assert "X-Request-ID" in response.headers

    data = response.json()
    assert data["status"] == 422
    assert data["title"] == "Validation Error"
    assert isinstance(data["errors"], list)
    fields = {err["field"] for err in data["errors"]}
    assert "body.username" in fields
    assert "body.age" in fields
    assert "body.email" in fields
    assert "body.password" in fields


def test_unexpected_exception():
    # Проверка обработки непредвиденного исключения со статусом 500
    response = client.get("/test/boom")

    assert response.status_code == 500
    assert "X-Request-ID" in response.headers
    data = response.json()
    assert data == {
        "status_code": 500,
        "error_type": "InternalServerError",
        "message": "Internal Server Error",
        "details": None,
    }


def test_http_exception_not_found():
    # Проверка обработки стандартного HTTPException
    response = client.get("/nonexistent-endpoint")

    assert response.status_code == 404
    assert "X-Request-ID" in response.headers
    data = response.json()
    assert data["status_code"] == 404
    assert data["error_type"] == "HTTPException"


def test_logs_are_written_to_file_and_masked(temp_log_file: Path):
    # Отправка ошибочных запросов и ожидание завершения фоновой записи логов
    boom_response = client.get("/test/boom")
    reg_response = client.post(
        "/users/register",
        json={
            "username": "alice",
            "age": 16,
            "email": "alice@example.com",
            "password": "Password1!",
        },
    )

    logger.complete()

    # Проверка наличия записей в файле и маскирования пароля
    assert temp_log_file.exists()
    lines = temp_log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2

    records = [json.loads(line)["record"] for line in lines]

    assert records[0]["extra"]["error_type"] == "RuntimeError"
    assert records[0]["extra"]["status_code"] == 500
    assert records[0]["extra"]["request_id"] == boom_response.headers["X-Request-ID"]

    assert records[1]["extra"]["error_type"] == "RequestValidationError"
    assert records[1]["extra"]["status_code"] == 422
    assert records[1]["extra"]["request_id"] == reg_response.headers["X-Request-ID"]
    logged_body = json.loads(records[1]["extra"]["body"])
    assert logged_body["password"] == "***"
