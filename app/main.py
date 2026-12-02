"""Punto de entrada de la API. Ejecutar con: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import health, predict, saludar
from app.core.config import settings
from app.services.model import ModelService


@asynccontextmanager
async def lifespan(app: FastAPI):
    # El modelo se carga una sola vez al arrancar y se reutiliza en cada request
    app.state.model_service = ModelService.from_registry(settings)
    yield


app = FastAPI(
    title="House Pricing API",
    description="Predicciones en línea del precio de viviendas con el modelo champion de MLflow.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(predict.router)
app.include_router(saludar.router)
