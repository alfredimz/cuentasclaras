"""Ruta de saldos y pagos sugeridos."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_session
from app.schemas import BalancesRead
from app.services import balances as balance_service

router = APIRouter(prefix="/balances", tags=["Saldos"])

SessionDependency = Annotated[Session, Depends(get_session)]


@router.get(
    "",
    response_model=BalancesRead,
    summary="Saldos y pagos sugeridos",
    description=(
        "Devuelve el saldo de cada roomie (positivo si le deben, negativo si "
        "debe) y los pagos que dejarían todas las cuentas en cero."
    ),
    response_description="Saldos de todos los roomies y pagos sugeridos.",
)
def get_balances(session: SessionDependency):
    return balance_service.get_balance_report(session)
