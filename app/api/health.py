"""Ruta de estado del servicio."""

from fastapi import APIRouter

from app.schemas import HealthRead

router = APIRouter(tags=["Estado"])


@router.get(
    "/health",
    response_model=HealthRead,
    summary="Estado del servicio",
    description="Indica que el servidor está en marcha y atiende peticiones.",
    response_description="El servidor está en marcha.",
)
def get_health():
    return {"status": "ok"}
