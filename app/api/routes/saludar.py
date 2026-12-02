"""Endpoint de ejemplo: recibe un nombre en el body y devuelve un saludo."""

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(tags=["ejemplos"])


class SaludoRequest(BaseModel):
    name: str = Field(..., min_length=1, examples=["Mario"])


class SaludoResponse(BaseModel):
    mensaje: str


@router.post("/saludar", response_model=SaludoResponse)
def saludar(body: SaludoRequest) -> SaludoResponse:
    return SaludoResponse(mensaje=f"Hola {body.name}, un saludo")
