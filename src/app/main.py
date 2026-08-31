from datetime import timedelta

from fastapi import FastAPI

from .auth import (
    ACCESS_TOKEN_EXPIRE_DAYS,
    DUMMY_HASH,
    CredentialsException,
    OAuth2PasswordFormDep,
    Token,
    create_jwt,
    password_hash,
)
from .database import SessionDep, create_db_and_tables
from .routes import loans, users
from .tables import User

app = FastAPI()
app.include_router(loans.router)
app.include_router(users.router)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.post("/token")
def get_access_token(form_data: OAuth2PasswordFormDep, session: SessionDep) -> Token:
    user = session.get(User, form_data.username)
    if user is None:
        raise CredentialsException

    if not password_hash.verify(form_data.password, user.hashed_pwd):
        # To prevent timing attacks, see ./src/app/auth.py
        password_hash.verify(form_data.password, DUMMY_HASH)
        raise CredentialsException

    json_web_token = create_jwt(
        username=user.username, expires_delta=timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    )

    return Token(access_token=json_web_token, token_type="bearer")
