"""Excepciones de dominio.

Los servicios señalan los fallos con estas excepciones y no conocen HTTP. La
capa de API decide el código de estado según la familia de la excepción.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorDetail:
    """Campo concreto al que se refiere un error."""

    field: str
    message: str


class DomainError(Exception):
    """Base de las excepciones de dominio.

    ``code`` es el identificador estable del error, ``message`` su explicación
    en español y ``details`` los campos afectados, si los hay.
    """

    code = "domain_error"
    default_message = "No se pudo completar la operación."

    def __init__(
        self,
        message: str | None = None,
        details: Sequence[ErrorDetail] = (),
    ) -> None:
        self.message = self.default_message if message is None else message
        self.details = tuple(details)
        super().__init__(self.message)


class BusinessRuleError(DomainError):
    """Los datos son válidos en su forma, pero incumplen una regla de negocio."""


class NotFoundError(DomainError):
    """El recurso indicado no existe."""


class ConflictError(DomainError):
    """La operación choca con el estado actual de los datos."""


class UnknownRoommateError(BusinessRuleError):
    """El cuerpo de la petición cita a un roomie que no existe."""

    code = "unknown_roommate"
    default_message = "Se hace referencia a un roomie que no existe."


class FutureDateError(BusinessRuleError):
    code = "future_date"
    default_message = "La fecha no puede ser posterior a hoy."

    def __init__(self, field: str = "date") -> None:
        super().__init__(details=[ErrorDetail(field, self.default_message)])


class InvalidDateRangeError(BusinessRuleError):
    code = "invalid_date_range"
    default_message = "La fecha inicial no puede ser posterior a la fecha final."

    def __init__(self) -> None:
        super().__init__(details=[ErrorDetail("date_from", self.default_message)])


class SameRoommatePaymentError(BusinessRuleError):
    code = "same_roommate_payment"
    default_message = "Quien paga y quien recibe no pueden ser el mismo roomie."

    def __init__(self) -> None:
        super().__init__(
            details=[ErrorDetail("to_roommate_id", self.default_message)]
        )


class PaymentNotFoundError(NotFoundError):
    code = "payment_not_found"
    default_message = "No existe el pago indicado."


class ExpenseNotFoundError(NotFoundError):
    code = "expense_not_found"
    default_message = "No existe el gasto indicado."


class RoommateNotFoundError(NotFoundError):
    code = "roommate_not_found"
    default_message = "No existe el roomie indicado."


class RoommateNameTakenError(ConflictError):
    code = "roommate_name_taken"
    default_message = "Ya existe un roomie con ese nombre."

    def __init__(self) -> None:
        super().__init__(details=[ErrorDetail("name", self.default_message)])


class RoommateHasMovementsError(ConflictError):
    code = "roommate_has_movements"
    default_message = (
        "No se puede eliminar el roomie porque tiene gastos o pagos registrados."
    )
