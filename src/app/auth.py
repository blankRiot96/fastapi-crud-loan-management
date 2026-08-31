import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import dotenv
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel

from app.database import SessionDep
from app.tables import User


class CredentialsException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or passowrd",
            headers={"WWW-Authenticate": "Bearer"},
        )


class TokenExpiredException(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session Expired, Login again",
        )


class Token(BaseModel):
    access_token: str
    token_type: str


dotenv.load_dotenv()

JWT_ENCODE_KEY = os.getenv("JWT_ENCODE_KEY")
JWT_ENCODE_ALGO = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30

password_hash = PasswordHash.recommended()
# To prevent timing attacks we verify against a dummy hash
# so that the response from the API is roughly the same
# whether the password was correct or incorrect
DUMMY_HASH = password_hash.hash("dummypassword")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

OAuth2PasswordFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]
TokenDep = Annotated[str, Depends(oauth2_scheme)]


def get_user(token: TokenDep, session: SessionDep) -> User:
    try:
        json_web_token = jwt.decode(
            token, key=JWT_ENCODE_KEY, algorithms=[JWT_ENCODE_ALGO]
        )
    except jwt.ExpiredSignatureError:
        raise TokenExpiredException

    user = session.get(User, json_web_token["sub"])
    if user is None:
        raise CredentialsException

    return user


UserDep = Annotated[User, Depends(get_user)]


def create_jwt(username: str, expires_delta: timedelta) -> str:
    payload = {"sub": username, "exp": datetime.now(UTC) + expires_delta}
    return jwt.encode(payload, key=JWT_ENCODE_KEY, algorithm=JWT_ENCODE_ALGO)
