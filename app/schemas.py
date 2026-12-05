import string
from pydantic import BaseModel, EmailStr, constr, conint, Field, field_validator
from typing import Any, Optional, List


class ErrorResponse(BaseModel):
    """Единая модель ответа об ошибке"""

    status_code: int
    error_type: str
    message: str
    details: Optional[Any] = None


class UserCreate(BaseModel):
    """Модель входных данных для регистрации пользователя"""
    username: str = Field(..., min_length=3, max_length=50)
    age: conint(gt=18)  # больше 18
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"

    @field_validator("password")
    @classmethod
    def validate_password_complexity(cls, value: str) -> str:
        # Проверка наличия цифры и специального символа в пароле
        if not any(ch.isdigit() for ch in value):
            raise ValueError("Password must contain at least one digit")
        if not any(ch in string.punctuation for ch in value):
            raise ValueError("Password must contain at least one special character")
        return value


class ValidationErrorDetail(BaseModel):
    field: str
    message: str
    code: str


class ProblemDetails(BaseModel):
    """Модель ответа об ошибке валидации по стандарту RFC 9457"""

    type: str = "https://example.com/problems/validation-error"
    title: str = "Validation Error"
    status: int = 422
    detail: str = "The request body failed validation."
    instance: str
    errors: Optional[List[ValidationErrorDetail]] = None
