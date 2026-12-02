"""Endpoints de predicción e información del modelo en servicio."""

from datetime import datetime, timezone
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Body, Depends

from app.api.dependencies import get_model_service
from app.schemas.house import (
    BatchPredictionResponse,
    HouseFeatures,
    HouseFullRecord,
    ModelDetails,
    MultipleRowsPredictionResponse,
    OneRowPredictionResponse,
    PredictionResponse,
    RowPrediction,
)
from app.services.model import ModelService

router = APIRouter(tags=["predicción"])


def _model_fields(service: ModelService) -> dict[str, str]:
    return {"model_name": service.name, "model_alias": service.alias, "model_version": service.version}


@router.post("/predict", response_model=PredictionResponse)
def predict(house: HouseFeatures, service: ModelService = Depends(get_model_service)):
    """Predice el precio de una vivienda."""
    [price] = service.predict([house])
    return PredictionResponse(sale_price=price, **_model_fields(service))


@router.post("/predict_one_row", response_model=OneRowPredictionResponse)
def predict_one_row(row: HouseFullRecord, service: ModelService = Depends(get_model_service)):
    """Predice el precio de una sola fila del dataset crudo.

    Acepta todas las columnas de train/test. El servicio se queda solo con las que pide el
    pipeline y descarta el resto antes de predecir.
    """
    requested_at = datetime.now(timezone.utc)
    [price] = service.predict([row])
    return OneRowPredictionResponse(prediction=price, requested_at=requested_at, **_model_fields(service))


@router.post("/predict_multiple_rows", response_model=MultipleRowsPredictionResponse)
def predict_multiple_rows(
    rows: Annotated[list[HouseFullRecord], Body(min_length=1)],
    service: ModelService = Depends(get_model_service),
):
    """Predice el precio de varias filas crudas en una sola llamada.

    Recibe un arreglo de filas con todas las columnas del dataset. Cada predicción lleva su
    propio UUID; todas comparten el timestamp de la solicitud.
    """
    requested_at = datetime.now(timezone.utc)
    prices = service.predict(rows)
    predictions = [RowPrediction(id=uuid4(), prediction=p, requested_at=requested_at) for p in prices]
    return MultipleRowsPredictionResponse(predictions=predictions, **_model_fields(service))


@router.post("/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(houses: list[HouseFeatures], service: ModelService = Depends(get_model_service)):
    """Predice el precio de varias viviendas en una sola llamada."""
    return BatchPredictionResponse(sale_prices=service.predict(houses), **_model_fields(service))


@router.get("/model", response_model=ModelDetails)
def model_info(service: ModelService = Depends(get_model_service)):
    """Modelo del registry que está sirviendo la API."""
    return ModelDetails(run_id=service.run_id, **_model_fields(service))
