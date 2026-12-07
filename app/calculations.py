"""Capa de cálculos: reparto, saldos, pagos sugeridos y totales del resumen.

Todas las funciones son puras: no leen la base de datos ni el reloj, no guardan
estado y no modifican sus argumentos. Todo importe es un entero de centavos; no
se usa aritmética de coma flotante.

Este módulo no depende de ninguna otra capa del proyecto.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass


class CalculationError(ValueError):
    """Los datos recibidos no permiten hacer el cálculo."""


@dataclass(frozen=True)
class ExpenseEntry:
    """Datos de un gasto que intervienen en los saldos."""

    amount_cents: int
    paid_by_id: int
    participant_ids: tuple[int, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "participant_ids", tuple(self.participant_ids))


@dataclass(frozen=True)
class PaymentEntry:
    """Datos de un pago entre roomies que intervienen en los saldos."""

    from_roommate_id: int
    to_roommate_id: int
    amount_cents: int


@dataclass(frozen=True)
class SuggestedPayment:
    """Pago propuesto para saldar las cuentas."""

    from_roommate_id: int
    to_roommate_id: int
    amount_cents: int


@dataclass(frozen=True)
class CategoryAmount:
    """Categoría e importe de un gasto, para los totales del resumen."""

    category: str
    amount_cents: int


@dataclass(frozen=True)
class SummaryTotals:
    """Total gastado y total de cada categoría."""

    total_cents: int
    by_category: dict[str, int]


def _is_integer(value: object) -> bool:
    """Indica si el valor es un entero de verdad; ``True`` y ``False`` no cuentan."""
    return isinstance(value, int) and not isinstance(value, bool)


def _require_positive_amount(value: object, label: str) -> int:
    if not _is_integer(value):
        raise CalculationError(
            f"{label} debe ser un número entero de centavos; se recibió {value!r}."
        )
    if value < 1:
        raise CalculationError(
            f"{label} debe ser de al menos 1 centavo; se recibió {value}."
        )
    return value


def _require_unique_ids(values: Iterable[object], label: str) -> list[int]:
    """Valida una lista de identificadores y la devuelve en orden ascendente."""
    identifiers = list(values)
    for identifier in identifiers:
        if not _is_integer(identifier):
            raise CalculationError(
                f"{label}: cada identificador debe ser un número entero; "
                f"se recibió {identifier!r}."
            )
    if len(set(identifiers)) != len(identifiers):
        raise CalculationError(f"{label}: hay identificadores repetidos.")
    return sorted(identifiers)


def split_equally(amount_cents: int, participant_ids: Iterable[int]) -> dict[int, int]:
    """Reparte un importe a partes iguales entre los participantes.

    Cada parte es el cociente entero del importe entre el número de
    participantes. Los centavos sobrantes se dan de uno en uno a los
    participantes en orden de identificador ascendente, de modo que la suma de
    las partes es siempre el importe.

    Devuelve un diccionario de identificador a centavos, ordenado por
    identificador ascendente.
    """
    amount = _require_positive_amount(amount_cents, "El importe")
    ordered_ids = _require_unique_ids(participant_ids, "Los participantes")
    if not ordered_ids:
        raise CalculationError("El reparto necesita al menos un participante.")

    base_share, leftover_cents = divmod(amount, len(ordered_ids))
    return {
        participant_id: base_share + (1 if position < leftover_cents else 0)
        for position, participant_id in enumerate(ordered_ids)
    }


def compute_balances(
    roommate_ids: Iterable[int],
    expenses: Iterable[ExpenseEntry],
    payments: Iterable[PaymentEntry],
) -> dict[int, int]:
    """Calcula el saldo de cada roomie.

    Saldo = lo que pagó en gastos − sus partes + pagos que hizo − pagos que
    recibió. Un saldo positivo significa que al roomie le deben; uno negativo,
    que debe. La suma de todos los saldos es siempre cero.

    Devuelve un diccionario de identificador a centavos con todos los roomies
    recibidos, también los de saldo cero, ordenado por identificador ascendente.
    """
    balances = {
        roommate_id: 0 for roommate_id in _require_unique_ids(roommate_ids, "Los roomies")
    }

    def require_known(roommate_id: object, role: str) -> None:
        if not _is_integer(roommate_id) or roommate_id not in balances:
            raise CalculationError(
                f"{role} ({roommate_id!r}) no está en la lista de roomies."
            )

    for expense in expenses:
        shares = split_equally(expense.amount_cents, expense.participant_ids)
        require_known(expense.paid_by_id, "Quien pagó un gasto")
        for participant_id in shares:
            require_known(participant_id, "Un participante de un gasto")
        balances[expense.paid_by_id] += expense.amount_cents
        for participant_id, share_cents in shares.items():
            balances[participant_id] -= share_cents

    for payment in payments:
        amount = _require_positive_amount(payment.amount_cents, "El monto de un pago")
        require_known(payment.from_roommate_id, "Quien hace un pago")
        require_known(payment.to_roommate_id, "Quien recibe un pago")
        if payment.from_roommate_id == payment.to_roommate_id:
            raise CalculationError(
                f"Un pago no puede ir de un roomie ({payment.from_roommate_id}) "
                "a sí mismo."
            )
        balances[payment.from_roommate_id] += amount
        balances[payment.to_roommate_id] -= amount

    return balances


def suggest_payments(balances: Mapping[int, int]) -> list[SuggestedPayment]:
    """Propone los pagos que dejan todos los saldos en cero.

    Algoritmo voraz: el roomie que más debe le paga al roomie al que más le
    deben el menor de los dos importes, y se repite hasta saldar. Los empates
    se resuelven por identificador ascendente. Con ``n`` roomies propone como
    máximo ``n − 1`` pagos; no garantiza el mínimo absoluto de transferencias.

    Los roomies con saldo cero se ignoran. Si todos están en cero, devuelve una
    lista vacía.
    """
    _require_unique_ids(balances.keys(), "Los saldos")
    for roommate_id, balance_cents in balances.items():
        if not _is_integer(balance_cents):
            raise CalculationError(
                f"El saldo del roomie {roommate_id} debe ser un número entero de "
                f"centavos; se recibió {balance_cents!r}."
            )
    total_cents = sum(balances.values())
    if total_cents != 0:
        raise CalculationError(
            f"Los saldos deben sumar cero y suman {total_cents} centavos."
        )

    debts = {
        roommate_id: -balance_cents
        for roommate_id, balance_cents in balances.items()
        if balance_cents < 0
    }
    credits = {
        roommate_id: balance_cents
        for roommate_id, balance_cents in balances.items()
        if balance_cents > 0
    }

    suggestions: list[SuggestedPayment] = []
    while debts:
        debtor_id = min(debts, key=lambda roommate_id: (-debts[roommate_id], roommate_id))
        creditor_id = min(
            credits, key=lambda roommate_id: (-credits[roommate_id], roommate_id)
        )
        amount_cents = min(debts[debtor_id], credits[creditor_id])
        suggestions.append(SuggestedPayment(debtor_id, creditor_id, amount_cents))

        debts[debtor_id] -= amount_cents
        credits[creditor_id] -= amount_cents
        if debts[debtor_id] == 0:
            del debts[debtor_id]
        if credits[creditor_id] == 0:
            del credits[creditor_id]
    return suggestions


def summarize_expenses(
    categories: Iterable[str], expenses: Iterable[CategoryAmount]
) -> SummaryTotals:
    """Suma los gastos por categoría y en total.

    El resultado incluye todas las categorías recibidas, en el mismo orden y
    también las que quedan en cero. El total es la suma de los totales por
    categoría.
    """
    by_category: dict[str, int] = {}
    for category in categories:
        if category in by_category:
            raise CalculationError(f"La categoría {category!r} está repetida.")
        by_category[category] = 0

    for expense in expenses:
        if expense.category not in by_category:
            raise CalculationError(
                f"La categoría {expense.category!r} no está entre las permitidas."
            )
        by_category[expense.category] += _require_positive_amount(
            expense.amount_cents, "El importe de un gasto"
        )

    return SummaryTotals(total_cents=sum(by_category.values()), by_category=by_category)
