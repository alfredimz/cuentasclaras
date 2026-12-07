"""Datos de demostración: tres roomies, seis gastos y un pago de ejemplo.

Se cargan con ``python run.py --demo`` y solo si la base de datos está vacía,
es decir, sin ningún roomie, ningún gasto y ningún pago. Si contiene algo, no
se toca.

Los datos no se escriben directamente en la base de datos: cada uno pasa por
el mismo esquema que valida las peticiones de la API y se guarda con el mismo
servicio que usan las rutas. Antes de la primera escritura se validan todos,
de modo que un dato inválido detiene la carga sin haber guardado nada.

Las fechas se calculan respecto a hoy, hacia atrás, y por eso nunca son
futuras.
"""

from __future__ import annotations

import datetime
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.clock import Clock, system_today
from app.config import DATABASE_PATH_VARIABLE, ConfigError, load_settings
from app.database import create_database_engine, create_session_factory, create_tables
from app.errors import DomainError
from app.models import Expense, Payment, Roommate
from app.schemas import ExpenseCreate, PaymentCreate, RoommateCreate
from app.services import expenses as expense_service
from app.services import payments as payment_service
from app.services import roommates as roommate_service
from app.services.roommates import build_name_key


@dataclass(frozen=True)
class DemoExpense:
    """Gasto de ejemplo; quien pagó y los participantes se citan por nombre."""

    description: str
    amount_cents: int
    days_ago: int
    category: str
    paid_by: str
    participants: tuple[str, ...]


@dataclass(frozen=True)
class DemoPayment:
    """Pago de ejemplo; quien paga y quien recibe se citan por nombre."""

    from_roommate: str
    to_roommate: str
    amount_cents: int
    days_ago: int


DEMO_ROOMMATES: tuple[str, ...] = ("Ana", "Luis", "Sofía")

DEMO_EXPENSES: tuple[DemoExpense, ...] = (
    DemoExpense("Renta del mes", 1_200_000, 20, "renta", "Ana", ("Ana", "Luis", "Sofía")),
    DemoExpense("Recibo de luz", 85_000, 12, "servicios", "Luis", ("Ana", "Luis", "Sofía")),
    DemoExpense("Internet", 59_900, 10, "servicios", "Sofía", ("Ana", "Luis", "Sofía")),
    DemoExpense(
        "Súper de la semana", 123_450, 6, "despensa", "Luis", ("Ana", "Luis", "Sofía")
    ),
    DemoExpense("Artículos de limpieza", 31_000, 4, "limpieza", "Sofía", ("Ana", "Sofía")),
    DemoExpense("Pizza del viernes", 45_000, 1, "otros", "Ana", ("Ana", "Luis")),
)

DEMO_PAYMENTS: tuple[DemoPayment, ...] = (DemoPayment("Luis", "Ana", 200_000, 3),)


class DemoDataError(Exception):
    """Los datos de demostración no son válidos; se detecta antes de escribir."""


class DemoDataSaveError(Exception):
    """La carga falló al guardar; la base puede haber quedado a medias."""


@dataclass(frozen=True)
class DatabaseContents:
    """Cuántos registros de cada tipo hay en la base de datos."""

    roommates: int
    expenses: int
    payments: int

    @property
    def is_empty(self) -> bool:
        return self.roommates == 0 and self.expenses == 0 and self.payments == 0

    def describe(self) -> str:
        return "{}, {} y {}".format(
            _counted(self.roommates, "roomie", "roomies"),
            _counted(self.expenses, "gasto", "gastos"),
            _counted(self.payments, "pago", "pagos"),
        )


@dataclass(frozen=True)
class DemoLoadResult:
    """Resultado de la carga: si se cargó y qué contiene la base al terminar."""

    loaded: bool
    contents: DatabaseContents


@dataclass(frozen=True)
class _ValidatedDemoData:
    roommates: tuple[RoommateCreate, ...]
    expenses: tuple[ExpenseCreate, ...]
    payments: tuple[PaymentCreate, ...]


def _counted(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def count_contents(session: Session) -> DatabaseContents:
    """Cuenta los roomies, los gastos y los pagos guardados."""

    def count(model: type) -> int:
        return session.execute(select(func.count()).select_from(model)).scalar_one()

    return DatabaseContents(
        roommates=count(Roommate), expenses=count(Expense), payments=count(Payment)
    )


def _first_error_message(error: ValidationError) -> str:
    first = error.errors()[0]
    field = ".".join(str(part) for part in first["loc"])
    return f"{field}: {first['msg']}" if field else str(first["msg"])


def _date_days_ago(today: datetime.date, days_ago: int, label: str) -> datetime.date:
    is_integer = isinstance(days_ago, int) and not isinstance(days_ago, bool)
    if not is_integer or days_ago < 0:
        raise DemoDataError(
            f"{label}: los días de antigüedad deben ser un entero igual o mayor "
            "que cero, para que la fecha no sea futura."
        )
    return today - datetime.timedelta(days=days_ago)


def _id_of(name: str, ids_by_name: Mapping[str, int], label: str) -> int:
    if name not in ids_by_name:
        raise DemoDataError(f"{label}: «{name}» no es un roomie de demostración.")
    return ids_by_name[name]


def _validate_demo_data(
    ids_by_name: Mapping[str, int], today: datetime.date
) -> _ValidatedDemoData:
    """Pasa todos los datos de demostración por los esquemas de la API.

    ``ids_by_name`` da el identificador de cada roomie de demostración. Además
    de lo que validan los esquemas, comprueba lo que depende del conjunto: que
    no haya nombres repetidos, que cada nombre citado exista, que ninguna
    fecha sea futura y que nadie se pague a sí mismo.
    """
    try:
        roommates = tuple(RoommateCreate(name=name) for name in DEMO_ROOMMATES)
    except ValidationError as error:
        raise DemoDataError(f"Roomie: {_first_error_message(error)}") from error
    name_keys = {build_name_key(roommate.name) for roommate in roommates}
    if len(name_keys) != len(roommates):
        raise DemoDataError("Hay roomies de demostración con el mismo nombre.")

    expenses: list[ExpenseCreate] = []
    for expense in DEMO_EXPENSES:
        label = f"Gasto «{expense.description}»"
        try:
            expenses.append(
                ExpenseCreate(
                    description=expense.description,
                    amount_cents=expense.amount_cents,
                    date=_date_days_ago(today, expense.days_ago, label),
                    category=expense.category,
                    paid_by_id=_id_of(expense.paid_by, ids_by_name, label),
                    participant_ids=[
                        _id_of(name, ids_by_name, label) for name in expense.participants
                    ],
                )
            )
        except ValidationError as error:
            raise DemoDataError(f"{label}: {_first_error_message(error)}") from error

    payments: list[PaymentCreate] = []
    for payment in DEMO_PAYMENTS:
        label = f"Pago de {payment.from_roommate} a {payment.to_roommate}"
        if payment.from_roommate == payment.to_roommate:
            raise DemoDataError(f"{label}: quien paga y quien recibe son el mismo roomie.")
        try:
            payments.append(
                PaymentCreate(
                    from_roommate_id=_id_of(payment.from_roommate, ids_by_name, label),
                    to_roommate_id=_id_of(payment.to_roommate, ids_by_name, label),
                    amount_cents=payment.amount_cents,
                    date=_date_days_ago(today, payment.days_ago, label),
                )
            )
        except ValidationError as error:
            raise DemoDataError(f"{label}: {_first_error_message(error)}") from error

    return _ValidatedDemoData(roommates, tuple(expenses), tuple(payments))


def load_demo_data(session: Session, clock: Clock) -> DemoLoadResult:
    """Carga los datos de demostración si la base de datos está vacía.

    Si la base contiene algún roomie, gasto o pago, no escribe nada y devuelve
    ``loaded=False`` con lo que encontró. Lanza ``DemoDataError`` si los datos
    de demostración no son válidos (antes de escribir) y ``DemoDataSaveError``
    si algo falla al guardar.
    """
    contents = count_contents(session)
    if not contents.is_empty:
        return DemoLoadResult(loaded=False, contents=contents)

    today = clock()
    # Validación completa antes de la primera escritura. Los identificadores
    # reales aún no existen, así que se usa la posición de cada roomie.
    provisional_ids = {name: position for position, name in enumerate(DEMO_ROOMMATES, 1)}
    validated = _validate_demo_data(provisional_ids, today)

    try:
        real_ids: dict[str, int] = {}
        for name, payload in zip(DEMO_ROOMMATES, validated.roommates):
            real_ids[name] = roommate_service.create_roommate(session, payload.name).id

        # Los mismos datos, ya con los identificadores que asignó la base.
        validated = _validate_demo_data(real_ids, today)
        for expense in validated.expenses:
            expense_service.create_expense(
                session,
                clock,
                description=expense.description,
                amount_cents=expense.amount_cents,
                date=expense.date,
                category=expense.category,
                paid_by_id=expense.paid_by_id,
                participant_ids=expense.participant_ids,
            )
        for payment in validated.payments:
            payment_service.create_payment(
                session,
                clock,
                from_roommate_id=payment.from_roommate_id,
                to_roommate_id=payment.to_roommate_id,
                amount_cents=payment.amount_cents,
                date=payment.date,
            )
    except (DomainError, DemoDataError, SQLAlchemyError) as error:
        session.rollback()
        raise DemoDataSaveError(str(error)) from error

    return DemoLoadResult(loaded=True, contents=count_contents(session))


def _say(text: str) -> None:
    print(text, flush=True)


def _recovery_instructions(database_path: Path) -> str:
    return (
        "Para volver a una base vacía, con CuentasClaras detenido, borra el "
        f"archivo «{database_path}» (borrarlo no se puede deshacer) o indica "
        f"otro archivo con la variable {DATABASE_PATH_VARIABLE}; después "
        "ejecuta de nuevo: python run.py --demo"
    )


def main() -> int:
    """Carga los datos de demostración en la base de datos configurada.

    Lo ejecuta ``run.py --demo`` antes de arrancar el servidor. Devuelve 0 si
    cargó los datos o si la base ya tenía datos y no se tocó, y 1 si falló.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            continue

    try:
        settings = load_settings()
        engine = create_database_engine(settings.database_path)
    except ConfigError as error:
        _say(f"Datos de demostración: la configuración no es válida. {error}")
        return 1

    try:
        create_tables(engine)
        with create_session_factory(engine)() as session:
            result = load_demo_data(session, system_today)
    except DemoDataError as error:
        _say(
            "Datos de demostración: no se cargaron porque un dato de ejemplo no "
            f"es válido; no se guardó nada. {error}"
        )
        return 1
    except DemoDataSaveError as error:
        _say(
            "Datos de demostración: la carga falló al guardar y la base puede "
            f"haber quedado con datos parciales. {error}"
        )
        _say(_recovery_instructions(settings.database_path))
        return 1
    except SQLAlchemyError as error:
        _say(f"Datos de demostración: no se pudo usar la base de datos. {error}")
        return 1
    finally:
        engine.dispose()

    if result.loaded:
        _say(f"Datos de demostración: cargados ({result.contents.describe()}).")
    else:
        _say(
            "Aviso: la base de datos ya contiene datos "
            f"({result.contents.describe()}); no se cargan los datos de "
            "demostración y no se modifica nada."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
