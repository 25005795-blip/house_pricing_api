from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_saludar():
    response = client.post("/saludar", json={"name": "Mario"})
    assert response.status_code == 200
    assert response.json() == {"mensaje": "Hola Mario, un saludo"}


def test_saludar_sin_name_devuelve_422():
    response = client.post("/saludar", json={})
    assert response.status_code == 422
