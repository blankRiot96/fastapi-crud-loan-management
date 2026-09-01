from fastapi.testclient import TestClient


def test_create_loan(auth_client: TestClient):
    response = auth_client.post(
        "/loans/create/",
        json={"amount": 1000, "interest": 10},
    )
    data = response.json()

    assert response.status_code == 200
    assert data["amount"] == 1000
    assert data["interest"] == 10


def test_list_loans(auth_client: TestClient):
    # Create some loans
    N = 5
    for _ in range(N):
        auth_client.post("/loans/create/", json={"amount": 1000, "interest": 10})

    # Check if all loans are listed
    response = auth_client.get("/loans/list/")
    data = response.json()

    assert len(data) == 5
