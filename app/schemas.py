"""Capa de esquemas: forma y validación de peticiones y respuestas."""

from __future__ import annotations

import datetime
import re
import unicodedata
from typing import Annotated, Literal, get_args

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    RootModel,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError

from app.models import (
    CATEGORIES,
    DESCRIPTION_MAX_LENGTH,
    MAX_AMOUNT_CENTS,
    MIN_AMOUNT_CENTS,
    NAME_MAX_LENGTH,
)

# Los errores de validación propios llevan este prefijo en su tipo. Su mensaje
# ya está en español y la capa de API lo muestra tal cual.
CUSTOM_ERROR_PREFIX = "cc_"

ISO_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

Category = Literal["renta", "servicios", "despensa", "limpieza", "otros"]

if get_args(Category) != CATEGORIES:
    raise RuntimeError(
        "Las categorías de los esquemas no coinciden con las de los modelos."
    )


ID_TEXT_PATTERN = re.compile(r"-?[0-9]+")
# Un identificador con más cifras que estas no cabe en la base de datos.
MAX_ID_DIGITS = 19
OUT_OF_RANGE_ID = 10**MAX_ID_DIGITS

# Categorías Unicode de los caracteres que no se ven: separadores, caracteres
# de control y caracteres de formato.
INVISIBLE_CATEGORIES = frozenset({"Zs", "Zl", "Zp", "Cc", "Cf"})


def clean_text(value: str, *, collapse_spaces: bool) -> str:
    """Limpia un texto escrito por el usuario y rechaza los caracteres no admitidos.

    Quita los espacios del principio y del final; con ``collapse_spaces``,
    además reduce a uno cada grupo de espacios interiores. Los tabuladores y
    saltos de línea cuentan como espacios. Unifica la forma Unicode del texto,
    para que una misma letra acentuada escrita de dos maneras se guarde igual.

    Rechaza los caracteres Unicode sueltos (mitades de un símbolo, que no se
    pueden guardar) y los caracteres de control que queden tras la limpieza.
    """
    if any(unicodedata.category(character) == "Cs" for character in value):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "text_invalid_unicode",
            "Contiene un carácter Unicode no válido.",
        )
    text = " ".join(value.split()) if collapse_spaces else value.strip()
    text = unicodedata.normalize("NFC", text)
    if any(unicodedata.category(character) == "Cc" for character in text):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "text_control_character",
            "No puede contener saltos de línea, tabuladores ni otros caracteres de control.",
        )
    return text


def has_visible_characters(text: str) -> bool:
    """Indica si el texto tiene al menos un carácter que se vea."""
    return any(
        unicodedata.category(character) not in INVISIBLE_CATEGORIES
        for character in text
    )


def _validate_id_text(value: object) -> int:
    """Convierte el identificador de una ruta o de un filtro, escrito como texto.

    Solo admite dígitos, con signo menos opcional; se aceptan ceros a la
    izquierda. Un número con demasiadas cifras para la base de datos se
    sustituye por un valor fuera de su rango, que los servicios tratan como
    inexistente.
    """
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if not isinstance(value, str) or not ID_TEXT_PATTERN.fullmatch(value):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "id_text",
            "Debe ser un número entero.",
        )
    negative = value.startswith("-")
    digits = value.lstrip("-").lstrip("0")
    if len(digits) > MAX_ID_DIGITS:
        return -OUT_OF_RANGE_ID if negative else OUT_OF_RANGE_ID
    return int(value)


def _validate_amount_cents(value: object) -> int:
    """Acepta solo un entero de centavos dentro del rango permitido."""
    is_integer = isinstance(value, int) and not isinstance(value, bool)
    if not is_integer or not MIN_AMOUNT_CENTS <= value <= MAX_AMOUNT_CENTS:
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "amount_cents",
            "Debe ser un entero entre {minimum} y {maximum}.",
            {"minimum": MIN_AMOUNT_CENTS, "maximum": MAX_AMOUNT_CENTS},
        )
    return value


def _validate_iso_date(value: object) -> datetime.date:
    """Acepta solo una fecha escrita como AAAA-MM-DD."""
    if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
        return value
    if not isinstance(value, str) or not ISO_DATE_PATTERN.fullmatch(value):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "date_format",
            "Debe ser una fecha con el formato AAAA-MM-DD.",
        )
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "date_invalid",
            "La fecha no existe en el calendario.",
        ) from None


def _validate_category(value: object) -> str:
    if not isinstance(value, str) or value not in CATEGORIES:
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "category",
            "Debe ser una de estas categorías: {categories}.",
            {"categories": ", ".join(CATEGORIES)},
        )
    return value


AmountCents = Annotated[
    int,
    BeforeValidator(_validate_amount_cents),
    Field(ge=MIN_AMOUNT_CENTS, le=MAX_AMOUNT_CENTS),
]
IsoDate = Annotated[datetime.date, BeforeValidator(_validate_iso_date)]
CategoryValue = Annotated[Category, BeforeValidator(_validate_category)]
RoommateId = Annotated[int, Field(strict=True)]
# Identificador recibido como texto, en la ruta o en un filtro.
IdText = Annotated[int, BeforeValidator(_validate_id_text)]


# --- Estado del servicio ---------------------------------------------------


class HealthRead(BaseModel):
    """Estado del servicio."""

    status: str


# --- Roomies ---------------------------------------------------------------


class RoommateNameInput(BaseModel):
    """Cuerpo de las peticiones que reciben el nombre de un roomie."""

    model_config = ConfigDict(extra="forbid")

    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        name = clean_text(value, collapse_spaces=True)
        if not has_visible_characters(name):
            raise PydanticCustomError(
                CUSTOM_ERROR_PREFIX + "name_blank",
                "El nombre no puede estar vacío.",
            )
        if len(name) > NAME_MAX_LENGTH:
            raise PydanticCustomError(
                CUSTOM_ERROR_PREFIX + "name_too_long",
                "El nombre no puede tener más de {max_length} caracteres.",
                {"max_length": NAME_MAX_LENGTH},
            )
        return name


class RoommateCreate(RoommateNameInput):
    """Alta de un roomie."""


class RoommateUpdate(RoommateNameInput):
    """Cambio de nombre de un roomie."""


class RoommateRead(BaseModel):
    """Roomie tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class RoommateList(RootModel[list[RoommateRead]]):
    """Lista de roomies."""


# --- Gastos ----------------------------------------------------------------


def _clean_description(value: str) -> str:
    description = clean_text(value, collapse_spaces=False)
    if not has_visible_characters(description):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "description_blank",
            "El concepto no puede estar vacío.",
        )
    if len(description) > DESCRIPTION_MAX_LENGTH:
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "description_too_long",
            "El concepto no puede tener más de {max_length} caracteres.",
            {"max_length": DESCRIPTION_MAX_LENGTH},
        )
    return description


def _check_participant_ids(value: list[int]) -> list[int]:
    if not value:
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "participants_empty",
            "Debe haber al menos un participante.",
        )
    if len(set(value)) != len(value):
        raise PydanticCustomError(
            CUSTOM_ERROR_PREFIX + "participants_repeated",
            "No puede haber participantes repetidos.",
        )
    return value


class ExpenseCreate(BaseModel):
    """Alta de un gasto. Si no se envía ``date``, se usa la fecha de hoy."""

    model_config = ConfigDict(extra="forbid")

    description: str
    amount_cents: AmountCents
    date: IsoDate = Field(default=None)
    category: CategoryValue
    paid_by_id: RoommateId
    participant_ids: list[RoommateId]

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        return _clean_description(value)

    @field_validator("participant_ids")
    @classmethod
    def validate_participant_ids(cls, value: list[int]) -> list[int]:
        return _check_participant_ids(value)


class ExpenseUpdate(BaseModel):
    """Edición parcial de un gasto: solo cambian los campos enviados."""

    model_config = ConfigDict(extra="forbid")

    description: str = Field(default=None)
    amount_cents: AmountCents = Field(default=None)
    date: IsoDate = Field(default=None)
    category: CategoryValue = Field(default=None)
    paid_by_id: RoommateId = Field(default=None)
    participant_ids: list[RoommateId] = Field(default=None)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        return _clean_description(value)

    @field_validator("participant_ids")
    @classmethod
    def validate_participant_ids(cls, value: list[int]) -> list[int]:
        return _check_participant_ids(value)

    @model_validator(mode="after")
    def require_some_field(self) -> ExpenseUpdate:
        if not self.model_fields_set:
            raise PydanticCustomError(
                CUSTOM_ERROR_PREFIX + "empty_update",
                "Envía al menos un campo para editar.",
            )
        return self


class ShareRead(BaseModel):
    """Parte de un participante en un gasto."""

    model_config = ConfigDict(from_attributes=True)

    roommate_id: int
    share_cents: int


class ExpenseRead(BaseModel):
    """Gasto tal como lo devuelve la API, con sus partes calculadas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    amount_cents: int
    date: datetime.date
    category: Category
    paid_by_id: int
    participant_ids: list[int]
    shares: list[ShareRead]


class ExpenseList(RootModel[list[ExpenseRead]]):
    """Lista de gastos."""


# --- Pagos -----------------------------------------------------------------


class PaymentCreate(BaseModel):
    """Alta de un pago entre roomies. Si no se envía ``date``, se usa hoy."""

    model_config = ConfigDict(extra="forbid")

    from_roommate_id: RoommateId
    to_roommate_id: RoommateId
    amount_cents: AmountCents
    date: IsoDate = Field(default=None)


class PaymentRead(BaseModel):
    """Pago tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    from_roommate_id: int
    to_roommate_id: int
    amount_cents: int
    date: datetime.date


class PaymentList(RootModel[list[PaymentRead]]):
    """Lista de pagos."""


# --- Saldos y resumen ------------------------------------------------------


class BalanceRead(BaseModel):
    """Saldo de un roomie: positivo si le deben, negativo si debe."""

    model_config = ConfigDict(from_attributes=True)

    roommate_id: int
    name: str
    balance_cents: int


class SuggestedPaymentRead(BaseModel):
    """Pago propuesto para saldar las cuentas; todavía no está registrado."""

    model_config = ConfigDict(from_attributes=True)

    from_roommate_id: int
    from_name: str
    to_roommate_id: int
    to_name: str
    amount_cents: int


class BalancesRead(BaseModel):
    """Saldos de todos los roomies y pagos sugeridos."""

    model_config = ConfigDict(from_attributes=True)

    balances: list[BalanceRead]
    suggested_payments: list[SuggestedPaymentRead]


class CategoryTotalRead(BaseModel):
    """Total gastado en una categoría."""

    model_config = ConfigDict(from_attributes=True)

    category: Category
    total_cents: int


class SummaryRead(BaseModel):
    """Total gastado y total por categoría, de todo el historial."""

    model_config = ConfigDict(from_attributes=True)

    total_cents: int
    by_category: list[CategoryTotalRead]


# --- Errores ---------------------------------------------------------------


class ErrorDetailSchema(BaseModel):
    """Campo concreto al que se refiere un error."""

    field: str
    message: str


class ErrorBody(BaseModel):
    """Contenido de un error."""

    code: str
    message: str
    details: list[ErrorDetailSchema]


class ErrorResponse(BaseModel):
    """Formato único de todas las respuestas de error."""

    error: ErrorBody
