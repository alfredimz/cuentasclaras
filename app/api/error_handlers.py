"""Manejadores globales de error.

Aquí, y solo aquí, se decide el código de estado HTTP de cada error. Todas las
respuestas de error tienen el formato único de la sección 5.3 del PRD.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors import (
    BusinessRuleError,
    ConflictError,
    DomainError,
    ErrorDetail,
    NotFoundError,
)
from app.schemas import (
    CUSTOM_ERROR_PREFIX,
    ErrorBody,
    ErrorDetailSchema,
    ErrorResponse,
)

VALIDATION_ERROR_CODE = "validation_error"
VALIDATION_ERROR_MESSAGE = "Los datos enviados no son válidos."
GENERIC_FIELD_MESSAGE = "El valor no es válido."
INTERNAL_ERROR_CODE = "internal_error"
INTERNAL_ERROR_MESSAGE = "Ocurrió un error interno. Inténtalo de nuevo."

# Mensaje en español para cada tipo de error de validación de Pydantic.
VALIDATION_MESSAGES = {
    "missing": "Este campo es obligatorio.",
    "extra_forbidden": "Este campo no está permitido.",
    "string_type": "Debe ser un texto.",
    "int_type": "Debe ser un número entero.",
    "int_parsing": "Debe ser un número entero.",
    "int_from_float": "Debe ser un número entero.",
    "json_invalid": "El cuerpo de la petición no es un JSON válido.",
    "model_attributes_type": "Debe ser un objeto JSON.",
    "model_type": "Debe ser un objeto JSON.",
    "dict_type": "Debe ser un objeto JSON.",
    "list_type": "Debe ser una lista.",
}

# Partes de la petición que FastAPI antepone al nombre del campo.
REQUEST_SECTIONS = ("body", "query", "path", "header", "cookie")

# Errores HTTP que genera el propio framework, fuera de los servicios.
HTTP_ERRORS = {
    404: ("not_found", "La ruta solicitada no existe."),
    405: ("method_not_allowed", "El método no está permitido en esta ruta."),
}
FALLBACK_HTTP_ERROR = ("http_error", "La petición no se pudo procesar.")

ERROR_DESCRIPTIONS = {
    400: "Los datos incumplen una regla de negocio.",
    404: "El recurso indicado no existe.",
    409: "La operación choca con el estado actual de los datos.",
    422: "Los datos no superan la validación.",
}


def error_responses(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """Documentación de las respuestas de error de una ruta, para ``/docs``."""
    return {
        status_code: {
            "model": ErrorResponse,
            "description": ERROR_DESCRIPTIONS[status_code],
        }
        for status_code in status_codes
    }


def build_error_response(
    status_code: int,
    code: str,
    message: str,
    details: Iterable[ErrorDetail] = (),
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    """Construye una respuesta con el formato único de error."""
    body = ErrorResponse(
        error=ErrorBody(
            code=code,
            message=message,
            details=[
                ErrorDetailSchema(field=detail.field, message=detail.message)
                for detail in details
            ],
        )
    )
    return JSONResponse(
        status_code=status_code,
        content=body.model_dump(),
        headers=dict(headers) if headers else None,
    )


def _field_name(error: Mapping[str, Any]) -> str:
    """Nombre del campo al que se refiere un error de validación."""
    location = [str(part) for part in error.get("loc", ())]
    if error.get("type") == "json_invalid" or not location:
        return "body"
    if location[0] in REQUEST_SECTIONS and len(location) > 1:
        location = location[1:]
    return ".".join(location)


def _field_message(error: Mapping[str, Any]) -> str:
    """Mensaje en español de un error de validación."""
    error_type = str(error.get("type", ""))
    if error_type.startswith(CUSTOM_ERROR_PREFIX):
        return str(error.get("msg", GENERIC_FIELD_MESSAGE))
    return VALIDATION_MESSAGES.get(error_type, GENERIC_FIELD_MESSAGE)


def register_error_handlers(app: FastAPI) -> None:
    """Registra en la aplicación los manejadores de todos los errores."""

    def domain_handler(status_code: int):
        async def handle(request: Request, error: DomainError) -> JSONResponse:
            return build_error_response(
                status_code, error.code, error.message, error.details
            )

        return handle

    app.add_exception_handler(BusinessRuleError, domain_handler(400))
    app.add_exception_handler(NotFoundError, domain_handler(404))
    app.add_exception_handler(ConflictError, domain_handler(409))

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, error: RequestValidationError
    ) -> JSONResponse:
        details = [
            ErrorDetail(_field_name(item), _field_message(item))
            for item in error.errors()
        ]
        return build_error_response(
            422, VALIDATION_ERROR_CODE, VALIDATION_ERROR_MESSAGE, details
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(
        request: Request, error: StarletteHTTPException
    ) -> JSONResponse:
        if error.status_code >= 500:
            return build_error_response(
                error.status_code, INTERNAL_ERROR_CODE, INTERNAL_ERROR_MESSAGE
            )
        if error.status_code == 400:
            # El framework responde 400 cuando no logra leer el cuerpo; para la
            # API es un dato que no supera el esquema, igual que un JSON truncado.
            return build_error_response(
                422,
                VALIDATION_ERROR_CODE,
                VALIDATION_ERROR_MESSAGE,
                [ErrorDetail("body", VALIDATION_MESSAGES["json_invalid"])],
            )
        code, message = HTTP_ERRORS.get(error.status_code, FALLBACK_HTTP_ERROR)
        return build_error_response(
            error.status_code, code, message, headers=error.headers
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
        # La traza la escribe el servidor en su consola; la respuesta no la incluye.
        return build_error_response(500, INTERNAL_ERROR_CODE, INTERNAL_ERROR_MESSAGE)
