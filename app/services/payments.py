"""Servicio de pagos entre roomies: alta, listado y eliminación.

Los pagos no se editan: para corregir uno, se elimina y se registra de nuevo.
El monto puede superar la deuda de quien paga; en ese caso los saldos cambian
de signo.
"""

from __future__ import annotations

import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import (
    ErrorDetail,
    FutureDateError,
    PaymentNotFoundError,
    SameRoommatePaymentError,
    UnknownRoommateError,
)
from app.models import Payment
from app.services.identifiers import is_storable_id
from app.services.roommates import find_existing_ids


def _require_existing_roommates(
    session: Session, from_roommate_id: int, to_roommate_id: int
) -> None:
    existing = find_existing_ids(session, {from_roommate_id, to_roommate_id})
    details = [
        ErrorDetail(field, f"No existe el roomie {roommate_id}.")
        for field, roommate_id in (
            ("from_roommate_id", from_roommate_id),
            ("to_roommate_id", to_roommate_id),
        )
        if roommate_id not in existing
    ]
    if details:
        raise UnknownRoommateError(details=details)


def list_payments(session: Session) -> list[Payment]:
    """Devuelve todos los pagos, del más reciente al más antiguo."""
    return list(
        session.scalars(select(Payment).order_by(Payment.date.desc(), Payment.id.desc()))
    )


def create_payment(
    session: Session,
    clock: Clock,
    *,
    from_roommate_id: int,
    to_roommate_id: int,
    amount_cents: int,
    date: datetime.date | None,
) -> Payment:
    """Registra un pago entre dos roomies distintos. Sin fecha, se usa la de hoy."""
    _require_existing_roommates(session, from_roommate_id, to_roommate_id)
    if from_roommate_id == to_roommate_id:
        raise SameRoommatePaymentError()
    payment_date = clock() if date is None else date
    if payment_date > clock():
        raise FutureDateError()

    payment = Payment(
        from_roommate_id=from_roommate_id,
        to_roommate_id=to_roommate_id,
        amount_cents=amount_cents,
        date=payment_date,
    )
    session.add(payment)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise UnknownRoommateError() from error
    return payment


def delete_payment(session: Session, payment_id: int) -> None:
    """Elimina de forma definitiva un pago."""
    payment = session.get(Payment, payment_id) if is_storable_id(payment_id) else None
    if payment is None:
        raise PaymentNotFoundError()
    session.delete(payment)
    session.commit()
