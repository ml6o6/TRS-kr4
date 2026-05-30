from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class ErrorResponse(BaseModel):
    error: str
    detail: str
    status_code: int


class ValidationErrorResponse(BaseModel):
    error: str
    detail: list[dict]
    status_code: int = 422


class ItemNotFoundException(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id
        self.detail = f"Item with id={item_id} not found"
        self.status_code = 404


class InsufficientStockException(Exception):
    def __init__(self, requested: int, available: int):
        self.detail = f"Requested {requested} units, but only {available} available"
        self.status_code = 409


async def item_not_found_handler(request: Request, exc: ItemNotFoundException):
    print(f"[ERROR] ItemNotFoundException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="ItemNotFoundException",
            detail=exc.detail,
            status_code=exc.status_code,
        ).model_dump(),
    )


async def insufficient_stock_handler(request: Request, exc: InsufficientStockException):
    print(f"[ERROR] InsufficientStockException: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="InsufficientStockException",
            detail=exc.detail,
            status_code=exc.status_code,
        ).model_dump(),
    )


async def validation_error_handler(request: Request, exc: RequestValidationError):
    print(f"[VALIDATION ERROR] path={request.url.path} errors={exc.errors()}")
    errors = [
        {"field": " → ".join(str(loc) for loc in e["loc"]), "message": e["msg"]}
        for e in exc.errors()
    ]
    status_code = 400 if any(e["loc"] and e["loc"][0] == "body" for e in exc.errors()) else 422
    return JSONResponse(
        status_code=status_code,
        content=ValidationErrorResponse(
            error="ValidationError",
            detail=errors,
            status_code=status_code
        ).model_dump(),
    )