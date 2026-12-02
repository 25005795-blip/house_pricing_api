"""Carga del modelo desde el Model Registry de MLflow y generación de predicciones."""

from dataclasses import dataclass

import mlflow
from mlflow import MlflowClient
import numpy as np
import pandas as pd

from app.core.config import Settings
from app.schemas.house import HouseFeatures

# Nombres de columna que espera el modelo, en el orden de su firma
FEATURE_COLUMNS = [f.alias or name for name, f in HouseFeatures.model_fields.items()]
NUMERIC_COLUMNS = [
    f.alias or name for name, f in HouseFeatures.model_fields.items() if f.annotation in (float, float | None)
]


@dataclass
class ModelService:
    model: object
    name: str
    alias: str
    version: str
    run_id: str

    @classmethod
    def from_registry(cls, settings: Settings) -> "ModelService":
        """Carga el modelo `models:/<nombre>@<alias>` del registry."""
        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        version = MlflowClient().get_model_version_by_alias(settings.model_name, settings.model_alias)
        # Los tipos confiables de skops se guardaron en el MLmodel al registrar el modelo
        model = mlflow.sklearn.load_model(settings.model_uri)
        return cls(model, settings.model_name, settings.model_alias, str(version.version), version.run_id)

    @property
    def feature_columns(self) -> list[str]:
        """Columnas que pide el pipeline, en su orden. sklearn las guarda en `feature_names_in_` al entrenar."""
        return list(getattr(self.model, "feature_names_in_", FEATURE_COLUMNS))

    def to_frame(self, houses: list[HouseFeatures]) -> pd.DataFrame:
        """Arma el DataFrame con todo lo recibido y se queda solo con las columnas del pipeline.

        El pipeline falla si recibe columnas de más, así que las que no usa se descartan aquí.
        """
        df = pd.DataFrame([h.model_dump(by_alias=True) for h in houses])
        df = df[self.feature_columns]
        # None -> NaN, igual que en los datos crudos con los que se entrenó
        numeric = [c for c in self.feature_columns if c in NUMERIC_COLUMNS]
        df[numeric] = df[numeric].astype("float64")
        return df.fillna(np.nan)

    def predict(self, houses: list[HouseFeatures]) -> list[float]:
        """Precio en dólares. El modelo predice log1p(SalePrice), por eso se revierte con expm1."""
        if not houses:
            return []
        return np.expm1(self.model.predict(self.to_frame(houses))).tolist()
