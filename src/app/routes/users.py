from typing import Annotated, Any

from fastapi import APIRouter, Form
from pydantic import BaseModel, Field

from app.auth import UserDep, password_hash
from app.database import SessionDep
from app.tables import User

router = APIRouter(prefix="/users", tags=["users"])


class UserRegistrationForm(BaseModel):
    username: str = Field(min_length=4, max_length=20)
    password: str = Field(min_length=8, max_length=30)


@router.post("/register")
async def register(
    form_data: Annotated[UserRegistrationForm, Form], session: SessionDep
) -> dict[str, Any]:

    user = User(
        username=form_data.username,
        balance=10_000,
        hashed_pwd=password_hash.hash(form_data.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    return {
        "success": "ok",
        "msg": "You have been awarded a starting balance of $10,000",
        "username": form_data.username,
    }


@router.get("/balance")
async def get_balance(user: UserDep) -> dict[str, Any]:
    return {"balance": user.balance, "username": user.username}


@router.delete("/delete")
async def delete(user: UserDep, session: SessionDep) -> dict[str, Any]:
    session.delete(user)
    session.commit()

    return {"ok": "success", "msg": f"User '{user.username}' successsfully deleted"}
