"""Servicio de roomies: alta, listado, cambio de nombre y eliminación.

Recibe los nombres ya validados por los esquemas (sin espacios sobrantes y con
la longitud permitida) y aplica las reglas que dependen de los datos guardados.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable

from sqlalchemy import exists, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import (
    RoommateHasMovementsError,
    RoommateNameTakenError,
    RoommateNotFoundError,
)
from app.models import Expense, Payment, Roommate, expense_participants
from app.services.identifiers import in_batches, is_storable_id, storable_ids


def build_name_key(name: str) -> str:
    """Clave con la que se compara la unicidad del nombre.

    No distingue mayúsculas de minúsculas, pero sí los acentos: «Sofia» y
    «Sofía» dan claves distintas.
    """
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", name).casefold())


def _get_roommate(session: Session, roommate_id: int) -> Roommate:
    roommate = (
        session.get(Roommate, roommate_id) if is_storable_id(roommate_id) else None
    )
    if roommate is None:
        raise RoommateNotFoundError()
    return roommate


def _name_key_is_taken(
    session: Session, name_key: str, excluded_id: int | None = None
) -> bool:
    query = select(Roommate.id).where(Roommate.name_key == name_key)
    if excluded_id is not None:
        query = query.where(Roommate.id != excluded_id)
    return session.execute(query.limit(1)).first() is not None


def _has_movements(session: Session, roommate_id: int) -> bool:
    """Indica si el roomie pagó o participa en un gasto, o hizo o recibió un pago."""
    query = select(
        or_(
            exists().where(Expense.paid_by_id == roommate_id),
            exists().where(expense_participants.c.roommate_id == roommate_id),
            exists().where(
                or_(
                    Payment.from_roommate_id == roommate_id,
                    Payment.to_roommate_id == roommate_id,
                )
            ),
        )
    )
    return bool(session.execute(query).scalar())


def find_existing_ids(session: Session, roommate_ids: Iterable[int]) -> set[int]:
    """Devuelve, de los identificadores recibidos, los que corresponden a un roomie.

    Los que no caben en la base de datos se dan por inexistentes, y la consulta
    se hace por lotes para admitir cualquier cantidad de identificadores.
    """
    existing: set[int] = set()
    for batch in in_batches(storable_ids(roommate_ids)):
        existing.update(
            session.scalars(select(Roommate.id).where(Roommate.id.in_(batch)))
        )
    return existing


def list_roommates(session: Session) -> list[Roommate]:
    """Devuelve todos los roomies por identificador ascendente."""
    return list(session.scalars(select(Roommate).order_by(Roommate.id)))


def create_roommate(session: Session, name: str) -> Roommate:
    """Da de alta un roomie; el nombre no puede coincidir con el de otro."""
    name_key = build_name_key(name)
    if _name_key_is_taken(session, name_key):
        raise RoommateNameTakenError()

    roommate = Roommate(name=name, name_key=name_key)
    session.add(roommate)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise RoommateNameTakenError() from error
    return roommate


def rename_roommate(session: Session, roommate_id: int, name: str) -> Roommate:
    """Cambia el nombre de un roomie; la unicidad no se compara contra sí mismo."""
    roommate = _get_roommate(session, roommate_id)
    name_key = build_name_key(name)
    if _name_key_is_taken(session, name_key, excluded_id=roommate.id):
        raise RoommateNameTakenError()

    roommate.name = name
    roommate.name_key = name_key
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise RoommateNameTakenError() from error
    return roommate


def delete_roommate(session: Session, roommate_id: int) -> None:
    """Elimina de forma definitiva un roomie que no tenga movimientos."""
    roommate = _get_roommate(session, roommate_id)
    if _has_movements(session, roommate.id):
        raise RoommateHasMovementsError()

    session.delete(roommate)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise RoommateHasMovementsError() from error
