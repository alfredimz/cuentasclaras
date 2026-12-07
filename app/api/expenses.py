"""Rutas de gastos."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_clock, get_session
from app.api.error_handlers import error_responses
from app.clock import Clock
from app.schemas import (
    CategoryValue,
    ExpenseCreate,
    ExpenseList,
    ExpenseRead,
    ExpenseUpdate,
    IdText,
    IsoDate,
)
from app.services import expenses as expense_service

router = APIRouter(prefix="/expenses", tags=["Gastos"])

SessionDependency = Annotated[Session, Depends(get_session)]
ClockDependency = Annotated[Clock, Depends(get_clock)]


@router.get(
    "",
    response_model=ExpenseList,
    summary="Lista de gastos",
    description=(
        "Devuelve los gastos que cumplen todos los filtros enviados, por fecha "
        "descendente. Sin filtros devuelve todos."
    ),
    response_description="Lista de gastos, con sus partes calculadas.",
    responses=error_responses(400, 422),
)
def list_expenses(
    session: SessionDependency,
    category: Annotated[
        CategoryValue | None, Query(description="Categoría del gasto.")
    ] = None,
    paid_by_id: Annotated[
        IdText | None, Query(description="Identificador de quien pagó.")
    ] = None,
    participant_id: Annotated[
        IdText | None, Query(description="Identificador de un participante.")
    ] = None,
    date_from: Annotated[
        IsoDate | None, Query(description="Fecha mínima, inclusive (AAAA-MM-DD).")
    ] = None,
    date_to: Annotated[
        IsoDate | None, Query(description="Fecha máxima, inclusive (AAAA-MM-DD).")
    ] = None,
):
    filters = expense_service.ExpenseFilters(
        category=category,
        paid_by_id=paid_by_id,
        participant_id=participant_id,
        date_from=date_from,
        date_to=date_to,
    )
    return expense_service.list_expenses(session, filters)


@router.post(
    "",
    response_model=ExpenseRead,
    status_code=201,
    summary="Alta de gasto",
    description=(
        "Registra un gasto y lo reparte a partes iguales entre sus participantes. "
        "Si no se envía la fecha, se usa la de hoy."
    ),
    response_description="Gasto creado, con sus partes calculadas.",
    responses=error_responses(400, 422),
)
def create_expense(
    payload: ExpenseCreate, session: SessionDependency, clock: ClockDependency
):
    return expense_service.create_expense(
        session,
        clock,
        description=payload.description,
        amount_cents=payload.amount_cents,
        date=payload.date,
        category=payload.category,
        paid_by_id=payload.paid_by_id,
        participant_ids=payload.participant_ids,
    )


@router.patch(
    "/{expense_id}",
    response_model=ExpenseRead,
    summary="Edición de gasto",
    description="Cambia los campos enviados de un gasto; los demás no se tocan.",
    response_description="Gasto con los cambios aplicados.",
    responses=error_responses(400, 404, 422),
)
def update_expense(
    expense_id: IdText,
    payload: ExpenseUpdate,
    session: SessionDependency,
    clock: ClockDependency,
):
    changes = {field: getattr(payload, field) for field in payload.model_fields_set}
    return expense_service.update_expense(session, clock, expense_id, changes)


@router.delete(
    "/{expense_id}",
    status_code=204,
    response_class=Response,
    summary="Eliminación de gasto",
    description="Elimina de forma definitiva un gasto.",
    response_description="Gasto eliminado; la respuesta no tiene cuerpo.",
    responses=error_responses(404, 422),
)
def delete_expense(expense_id: IdText, session: SessionDependency):
    expense_service.delete_expense(session, expense_id)
    return Response(status_code=204)
