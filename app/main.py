"""Fábrica de la aplicación."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import api_router
from app.api.error_handlers import register_error_handlers
from app.clock import Clock, system_today
from app.config import Settings, load_settings
from app.database import create_database_engine, create_session_factory, create_tables

API_PREFIX = "/api/v1"
APP_TITLE = "CuentasClaras"
APP_DESCRIPTION = "API para dividir gastos entre roomies."
APP_VERSION = "1.0.0"

STATIC_DIR = Path(__file__).resolve().parent / "static"
INDEX_FILE = STATIC_DIR / "index.html"


# Obliga al navegador a comprobar en cada carga si el archivo cambió, de modo
# que nunca muestre una versión atrasada de la interfaz.
REVALIDATE_HEADERS = {"Cache-Control": "no-cache"}


class RevalidatedStaticFiles(StaticFiles):
    """Archivos estáticos que el navegador revalida en cada carga."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers.update(REVALIDATE_HEADERS)
        return response


def register_interface(app: FastAPI) -> None:
    """Sirve la interfaz: la página en ``/`` y sus archivos en ``/static/``."""

    @app.get("/", include_in_schema=False)
    def get_index() -> FileResponse:
        return FileResponse(
            INDEX_FILE,
            media_type="text/html; charset=utf-8",
            headers=REVALIDATE_HEADERS,
        )

    app.mount("/static", RevalidatedStaticFiles(directory=STATIC_DIR), name="static")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Libera las conexiones de la base de datos al detener el servidor."""
    yield
    app.state.engine.dispose()


def create_app(settings: Settings | None = None, clock: Clock | None = None) -> FastAPI:
    """Construye una instancia nueva de la aplicación.

    Si no se recibe configuración, se carga la del entorno. Recibirla como
    argumento permite crear instancias independientes, por ejemplo con otra
    base de datos. Si no se recibe reloj, «hoy» es la fecha local del equipo;
    recibirlo permite fijar la fecha.

    La base de datos y sus tablas se crean aquí, antes de atender ninguna
    petición.
    """
    resolved_settings = load_settings() if settings is None else settings

    engine = create_database_engine(resolved_settings.database_path)
    create_tables(engine)

    app = FastAPI(
        title=APP_TITLE,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
        docs_url="/docs",
        redoc_url=None,
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)
    app.state.clock = system_today if clock is None else clock
    register_error_handlers(app)
    app.include_router(api_router, prefix=API_PREFIX)
    register_interface(app)
    return app
