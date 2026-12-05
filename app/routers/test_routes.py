from fastapi import APIRouter, Request

from app.exceptions import CustomExceptionA, CustomExceptionB

# Создание роутера
router = APIRouter(prefix="/test", tags=["error tests"])


@router.get("/a/{value}")
async def trigger_a(value: int):
    # Выброс CustomExceptionA при отрицательном значении
    if value < 0:
        raise CustomExceptionA("Value cannot be negative (CustomA)")
    return {"message": f"OK, value={value}"}


@router.get("/b/{item_id}")
async def trigger_b(item_id: int):
    # Выброс CustomExceptionB при отсутствии элемента
    if item_id > 100:
        raise CustomExceptionB(f"Item {item_id} not found")
    return {"message": f"Item {item_id} exists"}


@router.get("/boom")
async def boom():
    # Генерация непредвиденной ошибки сервера
    raise RuntimeError("Unexpected internal error")


@router.post("/echo")
async def echo(request: Request):
    # просто возвращаем то, что получили
    return await request.json()
