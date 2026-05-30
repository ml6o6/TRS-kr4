from itertools import count
from threading import Lock
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, conint, constr, EmailStr
from sqlalchemy.orm import Session

from database import get_db
from exceptions import (
    ItemNotFoundException,
    InsufficientStockException,
    item_not_found_handler,
    insufficient_stock_handler,
    validation_error_handler,
)
from models import Product

app = FastAPI(title="КР №4 — Технологии разработки серверных приложений")

app.add_exception_handler(ItemNotFoundException, item_not_found_handler)
app.add_exception_handler(InsufficientStockException, insufficient_stock_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)


#Задание 9.1 

class ProductOut(BaseModel):
    id: int
    title: str
    price: float
    count: int
    description: str
    check: bool
    model_config = {"from_attributes": True}


@app.get("/products", response_model=list[ProductOut], tags=["9.1 Alembic"])
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).all()


@app.get("/products/{product_id}", response_model=ProductOut, tags=["9.1 Alembic"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


#Задание 10.1

inventory: dict[int, dict] = {
    1: {"name": "Keyboard", "stock": 8},
    2: {"name": "Monitor", "stock": 0},
}


def find_item(item_id: int) -> dict:
    item = inventory.get(item_id)
    if item is None:
        raise ItemNotFoundException(item_id)
    return item


@app.get("/items/{item_id}", tags=["10.1 Custom Exceptions"])
def get_item(item_id: int):
    return find_item(item_id)


@app.post("/items/{item_id}/buy", tags=["10.1 Custom Exceptions"])
def buy_item(item_id: int, quantity: int = 1):
    item = find_item(item_id)
    available = item["stock"]
    if quantity > available:
        raise InsufficientStockException(requested=quantity, available=available)
    item["stock"] -= quantity
    return {"message": "Purchase successful", "remaining_stock": item["stock"]}


#Задание 10.2

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


class UserCreatedResponse(BaseModel):
    message: str
    user: dict


@app.post("/register", response_model=UserCreatedResponse, status_code=201, tags=["10.2 Validation"])
def register_user(user: User):
    return {"message": "User registered successfully", "user": user.model_dump(exclude={"password"})}


#Задания 11.1 / 11.2

users_db: dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


class UserIn(BaseModel):
    username: str
    age: int


class UserOut(BaseModel):
    id: int
    username: str
    age: int


@app.post("/users", response_model=UserOut, status_code=201, tags=["11.1 / 11.2 Tests"])
def create_user(user: UserIn):
    user_id = next_user_id()
    users_db[user_id] = user.model_dump()
    return {"id": user_id, **users_db[user_id]}


@app.get("/users/{user_id}", response_model=UserOut, tags=["11.1 / 11.2 Tests"])
def get_user(user_id: int):
    user_data = users_db.get(user_id)
    if user_data is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **user_data}


@app.delete("/users/{user_id}", status_code=204, tags=["11.1 / 11.2 Tests"])
def delete_user(user_id: int):
    if users_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=204)
