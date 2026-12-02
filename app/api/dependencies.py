"""Dependencias compartidas por los endpoints."""

from fastapi import HTTPException, Request

from app.services.model import ModelService


def get_model_service(request: Request) -> ModelService:
    service = getattr(request.app.state, "model_service", None)
    if service is None:
        raise HTTPException(status_code=503, detail="El modelo no está cargado")
    return service
