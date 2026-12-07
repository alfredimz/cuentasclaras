"""Servicio del resumen: total gastado y total por categoría.

Abarca siempre todo el historial de gastos; los pagos entre roomies no cuentan.
Las sumas las hace el módulo de cálculos.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.calculations import CategoryAmount, summarize_expenses
from app.models import CATEGORIES, Expense


@dataclass(frozen=True)
class CategoryTotal:
    """Total gastado en una categoría."""

    category: str
    total_cents: int


@dataclass(frozen=True)
class SummaryReport:
    """Total gastado y total de cada categoría, en el orden fijo de categorías."""

    total_cents: int
    by_category: tuple[CategoryTotal, ...]


def get_summary(session: Session) -> SummaryReport:
    """Calcula el resumen con todos los gastos guardados."""
    expenses = [
        CategoryAmount(category=category, amount_cents=amount_cents)
        for category, amount_cents in session.execute(
            select(Expense.category, Expense.amount_cents)
        )
    ]
    totals = summarize_expenses(CATEGORIES, expenses)
    return SummaryReport(
        total_cents=totals.total_cents,
        by_category=tuple(
            CategoryTotal(category, total_cents)
            for category, total_cents in totals.by_category.items()
        ),
    )
