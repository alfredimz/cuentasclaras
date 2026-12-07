"""Rutas de pagos entre roomies. Los pagos no se editan."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_clock, get_session
from app.api.error_handlers import error_responses
from app.clock import Clock
from app.schemas import IdText, PaymentCreate, PaymentList, PaymentRead
from app.services import payments as payment_service

router = APIRouter(prefix="/payments", tags=["Pagos"])

SessionDependency = Annotated[Session, Depends(get_session)]
ClockDependency = Annotated[Clock, Depends(get_clock)]


@router.get(
    "",
    response_model=PaymentList,
    summary="Lista de pagos",
    description="Devuelve todos los pagos entre roomies, por fecha descendente.",
    response_description="Lista de pagos.",
)
def list_payments(session: SessionDependency):
    return payment_service.list_payments(session)


@router.post(
    "",
    response_model=PaymentRead,
    status_code=201,
    summary="Alta de pago",
    description=(
        "Registra un pago entre dos roomies distintos. El monto puede superar la "
        "deuda. Si no se envía la fecha, se usa la de hoy."
    ),
    response_description="Pago registrado.",
    responses=error_responses(400, 422),
)
def create_payment(
    payload: PaymentCreate, session: SessionDependency, clock: ClockDependency
):
    return payment_service.create_payment(
        session,
        clock,
        from_roommate_id=payload.from_roommate_id,
        to_roommate_id=payload.to_roommate_id,
        amount_cents=payload.amount_cents,
        date=payload.date,
    )


@router.delete(
    "/{payment_id}",
    status_code=204,
    response_class=Response,
    summary="Eliminación de pago",
    description="Elimina de forma definitiva un pago.",
    response_description="Pago eliminado; la respuesta no tiene cuerpo.",
    responses=error_responses(404, 422),
)
def delete_payment(payment_id: IdText, session: SessionDependency):
    payment_service.delete_payment(session, payment_id)
    return Response(status_code=204)
