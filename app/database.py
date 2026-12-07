"""Acceso a la base de datos: motor, sesiones y creación de tablas.

No hay migraciones. Al arrancar se crean solo las tablas que falten y nunca se
modifica una tabla existente, de modo que los datos guardados se conservan. Si
el modelo de datos cambia, hay que borrar a mano el archivo de la base de datos
para que se cree de nuevo con la estructura actual.
"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from app.config import ConfigError
from app.models import Base


def _enable_foreign_keys(dbapi_connection, connection_record) -> None:
    """Activa las claves foráneas, que SQLite trae desactivadas por defecto."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_database_engine(database_path: Path) -> Engine:
    """Crea el motor de SQLite para el archivo indicado.

    Si la carpeta del archivo no existe, se crea. El archivo se crea solo la
    primera vez que se abre una conexión.
    """
    try:
        database_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise ConfigError(
            "No se pudo crear la carpeta de la base de datos "
            f"«{database_path.parent}»: {error}"
        ) from error

    engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    event.listen(engine, "connect", _enable_foreign_keys)
    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Devuelve la fábrica de sesiones ligada al motor."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def create_tables(engine: Engine) -> None:
    """Crea las tablas que falten, sin tocar las que ya existen."""
    Base.metadata.create_all(engine)
