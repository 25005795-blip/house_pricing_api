"""Pruebas de los endpoints de predicción con un modelo falso (no requieren MLflow)."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi.testclient import TestClient
import numpy as np
import pytest

from app.api.dependencies import get_model_service
from app.main import app
from app.schemas.house import EXAMPLE_FULL_ROW, EXAMPLE_HOUSE
from app.services.model import FEATURE_COLUMNS, ModelService


class FakeModel:
    # Igual que el pipeline real: sklearn guarda aquí las columnas con las que se entrenó
    feature_names_in_ = np.array(FEATURE_COLUMNS, dtype=object)

    def predict(self, df):
        assert list(df.columns) == FEATURE_COLUMNS
        return np.full(len(df), np.log1p(200_000.0))


@pytest.fixture
def client():
    service = ModelService(FakeModel(), "house_pricing_model", "champion", "4", "abc")
    app.dependency_overrides[get_model_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_predict(client):
    response = client.post("/predict", json=EXAMPLE_HOUSE)
    assert response.status_code == 200
    body = response.json()
    assert body["sale_price"] == pytest.approx(200_000.0)
    assert body["model_version"] == "4"


def test_predict_batch(client):
    response = client.post("/predict/batch", json=[EXAMPLE_HOUSE, EXAMPLE_HOUSE])
    assert response.status_code == 200
    assert response.json()["sale_prices"] == pytest.approx([200_000.0, 200_000.0])


def test_predict_valida_entrada(client):
    response = client.post("/predict", json={**EXAMPLE_HOUSE, "OverallQual": 15})
    assert response.status_code == 422


def test_campos_opcionales_pueden_faltar(client):
    house = {k: v for k, v in EXAMPLE_HOUSE.items() if k not in ("LotFrontage", "GarageType")}
    assert client.post("/predict", json=house).status_code == 200


def test_predict_one_row_con_todas_las_columnas(client):
    # El JSON trae las 80 columnas crudas; FakeModel verifica que solo le lleguen las 31 del pipeline
    assert len(EXAMPLE_FULL_ROW) == 80
    response = client.post("/predict_one_row", json=EXAMPLE_FULL_ROW)
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == pytest.approx(200_000.0)
    assert body["model_version"] == "4"
    requested_at = datetime.fromisoformat(body["requested_at"])
    assert abs(datetime.now(timezone.utc) - requested_at) < timedelta(minutes=1)


def test_predict_one_row_solo_con_las_columnas_del_modelo(client):
    assert client.post("/predict_one_row", json=EXAMPLE_HOUSE).status_code == 200


def test_predict_one_row_falta_columna_obligatoria(client):
    row = {k: v for k, v in EXAMPLE_FULL_ROW.items() if k != "GrLivArea"}
    assert client.post("/predict_one_row", json=row).status_code == 422


def test_predict_multiple_rows(client):
    rows = [EXAMPLE_FULL_ROW, EXAMPLE_HOUSE, EXAMPLE_FULL_ROW]
    response = client.post("/predict_multiple_rows", json=rows)
    assert response.status_code == 200
    body = response.json()
    assert body["model_version"] == "4"
    preds = body["predictions"]
    assert len(preds) == 3
    assert [p["prediction"] for p in preds] == pytest.approx([200_000.0] * 3)
    # Cada fila con su propio UUID; todas con el timestamp de la solicitud
    assert len({UUID(p["id"]) for p in preds}) == 3
    assert len({p["requested_at"] for p in preds}) == 1
    requested_at = datetime.fromisoformat(preds[0]["requested_at"])
    assert abs(datetime.now(timezone.utc) - requested_at) < timedelta(minutes=1)


def test_predict_multiple_rows_arreglo_vacio(client):
    assert client.post("/predict_multiple_rows", json=[]).status_code == 422


def test_predict_multiple_rows_una_fila_invalida(client):
    rows = [EXAMPLE_FULL_ROW, {**EXAMPLE_FULL_ROW, "OverallQual": 15}]
    response = client.post("/predict_multiple_rows", json=rows)
    assert response.status_code == 422
    # El error indica la posición de la fila con problemas
    assert response.json()["detail"][0]["loc"][:2] == ["body", 1]


def test_model_info(client):
    assert client.get("/model").json()["run_id"] == "abc"
