"""Servicio de saldos y pagos sugeridos.

Reúne los datos guardados y los entrega al módulo de cálculos, que es el único
que hace la aritmética. Este servicio solo añade los nombres al resultado.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.calculations import (
    ExpenseEntry,
    PaymentEntry,
    compute_balances,
    suggest_payments,
)
from app.models import Expense, Payment, Roommate


@dataclass(frozen=True)
class RoommateBalance:
    """Saldo de un roomie: positivo si le deben, negativo si debe."""

    roommate_id: int
    name: str
    balance_cents: int


@dataclass(frozen=True)
class NamedSuggestedPayment:
    """Pago sugerido, con los nombres de quien paga y de quien recibe."""

    from_roommate_id: int
    from_name: str
    to_roommate_id: int
    to_name: str
    amount_cents: int


@dataclass(frozen=True)
class BalanceReport:
    """Saldos de todos los roomies y pagos que los dejarían en cero."""

    balances: tuple[RoommateBalance, ...]
    suggested_payments: tuple[NamedSuggestedPayment, ...]


def get_balance_report(session: Session) -> BalanceReport:
    """Calcula los saldos y los pagos sugeridos con los datos actuales."""
    names = {
        roommate.id: roommate.name
        for roommate in session.scalars(select(Roommate).order_by(Roommate.id))
    }
    expenses = [
        ExpenseEntry(
            amount_cents=expense.amount_cents,
            paid_by_id=expense.paid_by_id,
            participant_ids=tuple(
                participant.id for participant in expense.participants
            ),
        )
        for expense in session.scalars(
            select(Expense).options(selectinload(Expense.participants))
        )
    ]
    payments = [
        PaymentEntry(
            from_roommate_id=payment.from_roommate_id,
            to_roommate_id=payment.to_roommate_id,
            amount_cents=payment.amount_cents,
        )
        for payment in session.scalars(select(Payment))
    ]

    balances = compute_balances(names.keys(), expenses, payments)
    suggestions = suggest_payments(balances)

    return BalanceReport(
        balances=tuple(
            RoommateBalance(roommate_id, names[roommate_id], balance_cents)
            for roommate_id, balance_cents in balances.items()
        ),
        suggested_payments=tuple(
            NamedSuggestedPayment(
                from_roommate_id=suggestion.from_roommate_id,
                from_name=names[suggestion.from_roommate_id],
                to_roommate_id=suggestion.to_roommate_id,
                to_name=names[suggestion.to_roommate_id],
                amount_cents=suggestion.amount_cents,
            )
            for suggestion in suggestions
        ),
    )
