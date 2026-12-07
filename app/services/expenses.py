"""Servicio de gastos: listado con filtros, alta, edición y eliminación.

Recibe los datos ya validados por los esquemas y aplica las reglas que dependen
de los datos guardados y de la fecha de hoy. Las partes de cada gasto no se
guardan: se calculan con el módulo de cálculos.
"""

from __future__ import annotations

import datetime
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.calculations import split_equally
from app.clock import Clock
from app.errors import (
    ErrorDetail,
    ExpenseNotFoundError,
    FutureDateError,
    InvalidDateRangeError,
    UnknownRoommateError,
)
from app.models import Expense, Roommate, expense_participants
from app.services.identifiers import in_batches, is_storable_id, storable_ids
from app.services.roommates import find_existing_ids


# Cuántos identificadores inexistentes se enumeran, como máximo, en un error.
MAX_LISTED_MISSING_IDS = 10


@dataclass(frozen=True)
class ExpenseShare:
    """Parte de un participante en un gasto."""

    roommate_id: int
    share_cents: int


@dataclass(frozen=True)
class ExpenseDetails:
    """Gasto con sus participantes y sus partes calculadas."""

    id: int
    description: str
    amount_cents: int
    date: datetime.date
    category: str
    paid_by_id: int
    participant_ids: tuple[int, ...]
    shares: tuple[ExpenseShare, ...]


@dataclass(frozen=True)
class ExpenseFilters:
    """Filtros del listado; los que valen ``None`` no se aplican."""

    category: str | None = None
    paid_by_id: int | None = None
    participant_id: int | None = None
    date_from: datetime.date | None = None
    date_to: datetime.date | None = None


def _to_details(expense: Expense) -> ExpenseDetails:
    shares = split_equally(
        expense.amount_cents, [participant.id for participant in expense.participants]
    )
    return ExpenseDetails(
        id=expense.id,
        description=expense.description,
        amount_cents=expense.amount_cents,
        date=expense.date,
        category=expense.category,
        paid_by_id=expense.paid_by_id,
        participant_ids=tuple(shares),
        shares=tuple(
            ExpenseShare(roommate_id, share_cents)
            for roommate_id, share_cents in shares.items()
        ),
    )


def _get_expense(session: Session, expense_id: int) -> Expense:
    expense = session.get(Expense, expense_id) if is_storable_id(expense_id) else None
    if expense is None:
        raise ExpenseNotFoundError()
    return expense


def _require_existing_roommates(
    session: Session,
    paid_by_id: int | None,
    participant_ids: Iterable[int] | None,
) -> None:
    """Exige que existan quien pagó y los participantes que se hayan indicado."""
    participants = list(participant_ids) if participant_ids is not None else []
    wanted = set(participants)
    if paid_by_id is not None:
        wanted.add(paid_by_id)
    existing = find_existing_ids(session, wanted)

    details: list[ErrorDetail] = []
    if paid_by_id is not None and paid_by_id not in existing:
        details.append(
            ErrorDetail("paid_by_id", f"No existe el roomie {paid_by_id}.")
        )
    missing = sorted(set(participants) - existing)
    if missing:
        listed = ", ".join(
            str(roommate_id) for roommate_id in missing[:MAX_LISTED_MISSING_IDS]
        )
        remaining = len(missing) - MAX_LISTED_MISSING_IDS
        if remaining > 0:
            listed += f" y {remaining} más"
        details.append(
            ErrorDetail("participant_ids", f"No existen estos roomies: {listed}.")
        )
    if details:
        raise UnknownRoommateError(details=details)


def _require_not_future(date: datetime.date, clock: Clock) -> None:
    if date > clock():
        raise FutureDateError()


def _load_participants(session: Session, participant_ids: Iterable[int]) -> list[Roommate]:
    """Carga los roomies indicados, por identificador ascendente y en lotes."""
    participants: list[Roommate] = []
    for batch in in_batches(storable_ids(participant_ids)):
        participants.extend(
            session.scalars(
                select(Roommate).where(Roommate.id.in_(batch)).order_by(Roommate.id)
            )
        )
    return participants


def _commit(session: Session) -> None:
    """Confirma los cambios; un roomie borrado entretanto cuenta como inexistente."""
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise UnknownRoommateError() from error


def list_expenses(session: Session, filters: ExpenseFilters) -> list[ExpenseDetails]:
    """Lista los gastos que cumplen todos los filtros, del más reciente al más antiguo."""
    if (
        filters.date_from is not None
        and filters.date_to is not None
        and filters.date_from > filters.date_to
    ):
        raise InvalidDateRangeError()

    # Un identificador que no cabe en la base no puede tener gastos.
    for roommate_id in (filters.paid_by_id, filters.participant_id):
        if roommate_id is not None and not is_storable_id(roommate_id):
            return []

    query = select(Expense).options(selectinload(Expense.participants))
    if filters.category is not None:
        query = query.where(Expense.category == filters.category)
    if filters.paid_by_id is not None:
        query = query.where(Expense.paid_by_id == filters.paid_by_id)
    if filters.participant_id is not None:
        query = query.where(
            Expense.id.in_(
                select(expense_participants.c.expense_id).where(
                    expense_participants.c.roommate_id == filters.participant_id
                )
            )
        )
    if filters.date_from is not None:
        query = query.where(Expense.date >= filters.date_from)
    if filters.date_to is not None:
        query = query.where(Expense.date <= filters.date_to)
    query = query.order_by(Expense.date.desc(), Expense.id.desc())

    return [_to_details(expense) for expense in session.scalars(query)]


def create_expense(
    session: Session,
    clock: Clock,
    *,
    description: str,
    amount_cents: int,
    date: datetime.date | None,
    category: str,
    paid_by_id: int,
    participant_ids: Iterable[int],
) -> ExpenseDetails:
    """Registra un gasto. Si no se indica fecha, se usa la de hoy."""
    participants = list(participant_ids)
    _require_existing_roommates(session, paid_by_id, participants)
    expense_date = clock() if date is None else date
    _require_not_future(expense_date, clock)

    expense = Expense(
        description=description,
        amount_cents=amount_cents,
        date=expense_date,
        category=category,
        paid_by_id=paid_by_id,
        participants=_load_participants(session, participants),
    )
    session.add(expense)
    _commit(session)
    return _to_details(expense)


def update_expense(
    session: Session,
    clock: Clock,
    expense_id: int,
    changes: Mapping[str, Any],
) -> ExpenseDetails:
    """Cambia los campos indicados de un gasto y deja intactos los demás.

    ``changes`` contiene solo los campos que se enviaron. Si incluye
    ``participant_ids``, la lista nueva sustituye por completo a la anterior.
    """
    expense = _get_expense(session, expense_id)
    _require_existing_roommates(
        session, changes.get("paid_by_id"), changes.get("participant_ids")
    )
    if "date" in changes:
        _require_not_future(changes["date"], clock)

    for field in ("description", "amount_cents", "date", "category", "paid_by_id"):
        if field in changes:
            setattr(expense, field, changes[field])
    if "participant_ids" in changes:
        expense.participants = _load_participants(session, changes["participant_ids"])

    _commit(session)
    return _to_details(expense)


def delete_expense(session: Session, expense_id: int) -> None:
    """Elimina de forma definitiva un gasto y su lista de participantes."""
    expense = _get_expense(session, expense_id)
    session.delete(expense)
    session.commit()
