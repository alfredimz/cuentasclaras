"""Ruta del resumen de gastos."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_session
from app.schemas import SummaryRead
from app.services import summary as summary_service

router = APIRouter(prefix="/summary", tags=["Resumen"])

SessionDependency = Annotated[Session, Depends(get_session)]


@router.get(
    "",
    response_model=SummaryRead,
    summary="Total gastado y total por categoría",
    description=(
        "Resume todo el historial de gastos. Muestra siempre las cinco "
        "categorías; los pagos entre roomies no cuentan como gasto."
    ),
    response_description="Total gastado y total de cada categoría.",
)
def get_summary(session: SessionDependency):
    return summary_service.get_summary(session)
