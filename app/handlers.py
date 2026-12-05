from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.logging_config import log_error
from app.schemas import ErrorResponse, ProblemDetails, ValidationErrorDetail


async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    """Обработчик пользовательского исключения A"""

    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomAError",
            message=exc.message,
            details=None
        ).model_dump()
    )


async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    """Обработчик пользовательского исключения B"""

    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="CustomBError",
            message=exc.message,
            details=None
        ).model_dump()
    )


async def global_exception_handler(request: Request, exc: Exception):
    """Глобальный обработчик непредвиденных исключений"""
    # Логирование ошибки и проброс X-Request-ID при внешнем перехвате
    await log_error(request, exc, 500)
    request_id = getattr(request.state, "request_id", None)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            status_code=500,
            error_type="InternalServerError",
            message="Internal Server Error",
            details=None
        ).model_dump(),
        headers={"X-Request-ID": request_id} if request_id else None
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Обработчик ошибок валидации запросов"""
    # Логирование ошибки валидации и сбор списка некорректных полей
    await log_error(request, exc, 422)
    errors = []
    for error in exc.errors():
        errors.append(ValidationErrorDetail(
            field=".".join(str(loc) for loc in error["loc"]),
            message=error["msg"],
            code=error["type"]
        ))
    problem = ProblemDetails(
        instance=str(request.url),
        errors=errors if errors else None
    )
    return JSONResponse(
        status_code=422,
        content=problem.model_dump(),
        headers={"Content-Type": "application/problem+json"}
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Обработчик стандартных HTTP-исключений"""

    await log_error(request, exc, exc.status_code)
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            error_type="HTTPException",
            message=str(exc.detail),
            details=None,
        ).model_dump(),
        headers=exc.headers,
    )
