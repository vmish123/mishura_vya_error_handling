from fastapi import APIRouter
from app.schemas import UserCreate, ProblemDetails

# Создание роутера
router = APIRouter(prefix="/users", tags=["users"])

problem_schema = ProblemDetails.model_json_schema()
defs = problem_schema.pop("$defs", {})
if "ValidationErrorDetail" in defs:
    problem_schema["properties"]["errors"]["anyOf"][0]["items"] = defs["ValidationErrorDetail"]


@router.post(
    "/register",
    responses={
        422: {
            "description": "Validation Error",
            "content": {
                "application/problem+json": {
                    "schema": problem_schema,
                    "example": {
                        "type": "https://example.com/problems/validation-error",
                        "title": "Validation Error",
                        "status": 422,
                        "detail": "The request body failed validation.",
                        "instance": "/users/register",
                        "errors": [
                            {
                                "field": "age",
                                "message": "ensure this value is greater than 18",
                                "code": "value_error.number.not_gt",
                            },
                            {
                                "field": "email",
                                "message": "value is not a valid email address",
                                "code": "value_error.email",
                            },
                        ],
                    },
                }
            },
        }
    },
)
async def register(user: UserCreate):
    # Возврат основных данных зарегистрированного пользователя
    return {"username": user.username, "email": user.email}
