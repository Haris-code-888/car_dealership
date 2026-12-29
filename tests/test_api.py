from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app

CAR = {"company_name": "Toyota", "model": "Corolla"}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def sign_up(client):
    email = f"{uuid4().hex}@example.com"
    password = "test-password-123"
    user = {"username": "tester", "email": email, "password": password}
    client.post("/auth/register", json=user).raise_for_status()
    response = client.post("/auth/login", data={"username": email, "password": password})
    response.raise_for_status()
    return response.json()


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_vehicle_crud(client):
    headers = bearer(sign_up(client)["access_token"])
    assert client.get("/vechiles/", headers=headers).json() == []

    created = client.post("/vechiles", headers=headers, json=CAR).json()
    assert client.get("/vechiles/", headers=headers).json() == [created]

    url = f"/vechiles/{created['id']}"
    client.put(url, headers=headers, json={**CAR, "model": "Yaris"}).raise_for_status()
    assert client.get("/vechiles/", headers=headers).json()[0]["model"] == "Yaris"

    client.delete(url, headers=headers).raise_for_status()
    assert client.get("/vechiles/", headers=headers).json() == []


def test_refresh_token(client):
    tokens = sign_up(client)

    response = client.post("/auth/refresh", json={"refresh_token": tokens["token_refresh"]})
    response.raise_for_status()
    assert "access_token" in response.json()

    protected = client.get("/vechiles/", headers=bearer(response.json()["access_token"]))
    assert protected.status_code == 200


def test_access_rules(client):
    owner = sign_up(client)
    other = bearer(sign_up(client)["access_token"])
    created = client.post("/vechiles", headers=bearer(owner["access_token"]), json=CAR).json()
    url = f"/vechiles/{created['id']}"

    assert client.get(url, headers=other).status_code == 404
    assert client.delete(url, headers=other).status_code == 404
    assert client.get("/vechiles/", headers=bearer(owner["token_refresh"])).status_code == 401
    assert client.get("/vechiles/").status_code == 401