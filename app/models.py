"""Capa de modelos: tablas y relaciones de la base de datos.

Sigue la sección 4 del PRD. Todo importe es un entero de centavos. Las partes
de cada gasto no se guardan: se calculan a partir del monto y los participantes.
"""

from __future__ import annotations

import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

CATEGORIES = ("renta", "servicios", "despensa", "limpieza", "otros")
MIN_AMOUNT_CENTS = 1
MAX_AMOUNT_CENTS = 99_999_999
NAME_MAX_LENGTH = 40
DESCRIPTION_MAX_LENGTH = 100
CATEGORY_MAX_LENGTH = max(len(category) for category in CATEGORIES)

AMOUNT_RANGE_RULE = f"amount_cents BETWEEN {MIN_AMOUNT_CENTS} AND {MAX_AMOUNT_CENTS}"
CATEGORY_RULE = "category IN ({})".format(
    ", ".join(f"'{category}'" for category in CATEGORIES)
)

NAMING_CONVENTION = {
    "pk": "pk_%(table_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
}


class Base(DeclarativeBase):
    """Base de todos los modelos; da nombres estables a las restricciones."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


expense_participants = Table(
    "expense_participants",
    Base.metadata,
    Column(
        "expense_id",
        Integer,
        ForeignKey("expenses.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "roommate_id",
        Integer,
        ForeignKey("roommates.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
)


class Roommate(Base):
    """Persona que comparte el departamento."""

    __tablename__ = "roommates"
    __table_args__ = ({"sqlite_autoincrement": True},)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH), nullable=False)
    name_key: Mapped[str] = mapped_column(
        String(NAME_MAX_LENGTH), nullable=False, unique=True
    )


class Expense(Base):
    """Gasto que pagó un roomie y que se reparte entre sus participantes."""

    __tablename__ = "expenses"
    __table_args__ = (
        CheckConstraint(AMOUNT_RANGE_RULE, name="amount_cents_range"),
        CheckConstraint(CATEGORY_RULE, name="category_allowed"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    description: Mapped[str] = mapped_column(
        String(DESCRIPTION_MAX_LENGTH), nullable=False
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    category: Mapped[str] = mapped_column(String(CATEGORY_MAX_LENGTH), nullable=False)
    paid_by_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("roommates.id", ondelete="RESTRICT"), nullable=False
    )

    paid_by: Mapped[Roommate] = relationship(foreign_keys=[paid_by_id])
    participants: Mapped[list[Roommate]] = relationship(
        secondary=expense_participants, order_by=Roommate.id
    )


class Payment(Base):
    """Dinero que un roomie le entrega a otro."""

    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint(AMOUNT_RANGE_RULE, name="amount_cents_range"),
        CheckConstraint(
            "from_roommate_id <> to_roommate_id", name="different_roommates"
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    from_roommate_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("roommates.id", ondelete="RESTRICT"), nullable=False
    )
    to_roommate_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("roommates.id", ondelete="RESTRICT"), nullable=False
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)

    from_roommate: Mapped[Roommate] = relationship(foreign_keys=[from_roommate_id])
    to_roommate: Mapped[Roommate] = relationship(foreign_keys=[to_roommate_id])
