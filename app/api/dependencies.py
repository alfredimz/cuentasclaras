"""Dependencias de FastAPI que comparten las rutas."""

from __future__ import annotations

from collections.abc import Iterator

from fastapi import Request
from sqlalchemy.orm import Session

from app.clock import Clock


def get_session(request: Request) -> Iterator[Session]:
    """Entrega una sesión de base de datos por petición y la cierra al terminar.

    La sesión sale de la fábrica de la aplicación que atiende la petición. Una
    prueba puede cambiar de base de datos creando la aplicación con otra ruta o
    sustituyendo esta dependencia.
    """
    session: Session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_clock(request: Request) -> Clock:
    """Entrega el reloj de la aplicación que atiende la petición.

    Una prueba puede fijar la fecha creando la aplicación con otro reloj o
    sustituyendo esta dependencia.
    """
    return request.app.state.clock
