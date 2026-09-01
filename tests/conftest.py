import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, StaticPool, create_engine

from app.database import get_session
from app.main import app


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite:///", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session


def authenticate_user(client: TestClient) -> None:
    credentials = {"username": "testuser", "password": "testpassword"}
    response = client.post("/users/register/", json=credentials)
    response = client.post("/token/", data=credentials)
    token = response.json().get("access_token")
    client.headers.update({"Authorization": f"Bearer {token}"})


@pytest.fixture
def client(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)

    yield client
    app.dependency_overrides.clear()


@pytest.fixture
def auth_client(client: TestClient):
    authenticate_user(client)
    return client
