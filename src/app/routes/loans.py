from typing import Annotated, Any

from fastapi import APIRouter, Body, HTTPException, status
from pydantic import BaseModel
from sqlmodel import select

from app.auth import UserDep
from app.database import SessionDep
from app.tables import Loan, LoanStatus

router = APIRouter(prefix="/loans", tags=["loans"])


class LoanCreate(BaseModel):
    amount: float
    interest: float


@router.post("/create")
async def create(
    info: Annotated[LoanCreate, Body()], user: UserDep, session: SessionDep
) -> Loan:
    loan = Loan(
        amount=info.amount,
        interest=info.interest,
        status=LoanStatus.PENDING,
        user_id=user.username,
    )
    session.add(loan)
    session.commit()
    session.refresh(loan)

    return loan


@router.get("/list")
async def list_loans(session: SessionDep) -> list[Loan]:
    return list(session.exec(select(Loan)).all())


@router.patch("/fund")
async def fund(
    loan_id: Annotated[int, Body()], session: SessionDep, user: UserDep
) -> Loan:
    loan = session.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Loan not found")

    if user.username == loan.user_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot fund your own loan")

    if loan.status == LoanStatus.FUNDED:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Loan already funded!")

    if loan.amount > user.balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "err": "Insufficient balance to fund this loan",
                "loan_id": loan_id,
                "user.balance": user.balance,
                "loan.amount": loan.amount,
            },
        )

    user.balance -= loan.amount
    loan.status = LoanStatus.FUNDED
    loan.funded_by_user_id = user.username

    session.commit()
    session.refresh(loan)

    return loan


@router.delete("/delete")
async def delete(
    loan_id: Annotated[int, Body()], user: UserDep, session: SessionDep
) -> dict[str, Any]:
    loan = session.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Loan not found")

    if user.username != loan.user_id:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Cannot delete someone else's loan"
        )

    session.delete(loan)
    session.commit()

    return {"ok": "success", "msg": f"Loan {loan.id} has been deleted successfully"}
