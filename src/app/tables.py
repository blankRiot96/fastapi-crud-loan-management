from enum import Enum, auto

from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    username: str = Field(primary_key=True, min_length=4, max_length=20)
    balance: float = Field()
    hashed_pwd: str


class LoanStatus(Enum):
    PENDING = auto()
    FUNDED = auto()


class Loan(SQLModel, table=True):
    id: int | None = Field(primary_key=True, default=None)
    amount: float = Field()
    interest: float = Field()
    status: LoanStatus = Field(default=LoanStatus.PENDING)
    user_id: str = Field()
    funded_by_user_id: str | None = Field(default=None)
