"""Configuración de la API leída de variables de entorno (archivo .env opcional)."""

from dataclasses import dataclass, field
import os
from pathlib import Path

from dotenv import load_dotenv

API_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(API_ROOT / ".env")

# Por defecto se usa el tracking local del proyecto de entrenamiento, ubicado en la carpeta hermana
_DEFAULT_TRACKING_URI = f"sqlite:///{(API_ROOT.parent / 'House_pricing' / 'mlflow.db').as_posix()}"

def _env(name: str, default: str) -> str:
    return os.getenv(name) or default


@dataclass(frozen=True)
class Settings:
    mlflow_tracking_uri: str = field(default_factory=lambda: _env("MLFLOW_TRACKING_URI", _DEFAULT_TRACKING_URI))
    model_name: str = field(default_factory=lambda: _env("MODEL_NAME", "house_pricing_model"))
    model_alias: str = field(default_factory=lambda: _env("MODEL_ALIAS", "champion"))

    @property
    def model_uri(self) -> str:
        return f"models:/{self.model_name}@{self.model_alias}"


settings = Settings()
