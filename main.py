from __future__ import annotations

from contextlib import asynccontextmanager
from http import HTTPStatus
from models.User import User
from models.AppStatus import AppStatus
import uvicorn
from fastapi import FastAPI, HTTPException, Path as PathParam, Query, Depends
import json
import os
from pathlib import  Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi_pagination import Page, add_pagination, paginate, Params
from typing import Literal, get_args

_users: list[User] = []
AllowedSizes = Literal[5, 20, 25, 50, 100]
ALLOWED_SIZES: tuple[int, ...] = get_args(AllowedSizes)  # (5, 20, 25, 50, 100)

def pagination_params(
    page: int = Query(ge=1, description="Номер страницы >=1"),
    size: int = Query(description=f"Размер страницы {ALLOWED_SIZES}"),
) -> Params:
    # тут size уже int; валидируем набор
    if size not in ALLOWED_SIZES:
        raise HTTPException(
            status_code=422,
            detail={"loc": ["query", "size"], "msg": f"size must be one of {ALLOWED_SIZES}"}
        )
    return Params(page=page, size=size)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _users
    _users = _load_users()
    yield
app = FastAPI(title="Users API", version="1.0.0", lifespan=lifespan)
add_pagination(app)

def _load_users() -> list[User]:
    data_path = Path(__file__).parent / "users.json"
    if not data_path.exists():
        return []

    with data_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    users = [User.model_validate(u) for u in data]
    return users

@app.get("/", tags=["Health"])
async def root():
    return {"message": "Hello", "version": app.version}

@app.get("/status", tags=["Health"], response_model=AppStatus, status_code=HTTPStatus.OK)
def status() -> AppStatus:
    return AppStatus(users=bool(_users))

@app.get("/api/users", response_model=Page[User], status_code=HTTPStatus.OK)
def get_users(params: Params = Depends(pagination_params)) -> Page[User]:
    return paginate(_users, params)

@app.get("/api/users/{user_id}", response_model=User, status_code=HTTPStatus.OK, responses={
    422: {"description": "Invalid path parameter: user_id must be integer > 0"},
    404: {"description": "User not found"},
})
def get_user(
        user_id: int = PathParam(
            ..., gt=0, description="id должен быть больше 0", example=1
        )
)-> User:
    idx = user_id -1
    try:
        return _users[idx]
    except IndexError:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail="user not found"
        ) from None

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        content={
            "error": "invalid_path_parameter",
            "detail": exc.errors(),   # стандартные детали FastAPI/Pydantic
        },
    )

if __name__ == "__main__":
    with open("users.json") as f:
        users = json.load(f)

    for user in users:
        User.model_validate(user)

    uvicorn.run("main:app", host="localhost", port=8002, reload=True)