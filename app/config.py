"""Configuración de la aplicación.

Cada valor se toma, por este orden, de una variable de entorno real, del
archivo ``.env`` de la carpeta del proyecto o de su valor por defecto. El
archivo ``.env`` es opcional: la aplicación arranca sin él.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

HOST_VARIABLE = "CUENTASCLARAS_HOST"
PORT_VARIABLE = "CUENTASCLARAS_PORT"
DATABASE_PATH_VARIABLE = "CUENTASCLARAS_DATABASE_PATH"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = "8000"
DEFAULT_DATABASE_PATH = "data/cuentasclaras.db"

MIN_PORT = 1
MAX_PORT = 65535


class ConfigError(Exception):
    """La configuración contiene un valor que impide arrancar."""


@dataclass(frozen=True)
class Settings:
    """Valores de configuración ya validados."""

    host: str
    port: int
    database_path: Path


def read_env_file(path: Path) -> dict[str, str]:
    """Lee un archivo ``.env`` y devuelve sus pares clave-valor.

    Admite líneas ``CLAVE=valor``, líneas en blanco y comentarios que empiezan
    por ``#``. El valor puede ir entre comillas simples o dobles. Si el archivo
    no existe, devuelve un diccionario vacío.
    """
    if not path.is_file():
        return {}

    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(
            f"No se pudo leer el archivo {path.name}: {error}. "
            "Guárdalo con codificación UTF-8."
        ) from error

    values: dict[str, str] = {}
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        key = key.strip()
        if not separator or not key:
            raise ConfigError(
                f"La línea {line_number} de {path.name} no tiene el formato "
                f"CLAVE=valor: «{raw_line.strip()}»."
            )
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        values[key] = value
    return values


def _parse_host(value: str) -> str:
    host = value.strip()
    if not host:
        raise ConfigError(f"{HOST_VARIABLE} no puede estar vacía.")
    if any(character.isspace() for character in host):
        raise ConfigError(
            f"{HOST_VARIABLE} no puede contener espacios; se recibió «{value}»."
        )
    return host


def _parse_port(value: str) -> int:
    text = value.strip()
    if not text.isascii() or not text.isdigit():
        raise ConfigError(
            f"{PORT_VARIABLE} debe ser un número entero entre {MIN_PORT} y "
            f"{MAX_PORT}; se recibió «{value}»."
        )
    port = int(text)
    if not MIN_PORT <= port <= MAX_PORT:
        raise ConfigError(
            f"{PORT_VARIABLE} debe estar entre {MIN_PORT} y {MAX_PORT}; "
            f"se recibió {port}."
        )
    return port


def _parse_database_path(value: str) -> Path:
    text = value.strip()
    if not text:
        raise ConfigError(f"{DATABASE_PATH_VARIABLE} no puede estar vacía.")
    path = Path(text)
    if not path.is_absolute():
        path = BASE_DIR / path
    if path.is_dir():
        raise ConfigError(
            f"{DATABASE_PATH_VARIABLE} debe ser la ruta de un archivo, pero "
            f"«{value}» es una carpeta."
        )
    return path


def load_settings(
    environ: Mapping[str, str] | None = None,
    env_file: Path | None = None,
) -> Settings:
    """Construye la configuración a partir del entorno y del archivo ``.env``.

    ``environ`` y ``env_file`` permiten sustituir el entorno real y el archivo
    por otros; si no se indican, se usan ``os.environ`` y el ``.env`` de la
    carpeta del proyecto.
    """
    environment = os.environ if environ is None else environ
    file_values = read_env_file(ENV_FILE if env_file is None else env_file)

    def resolve(name: str, default: str) -> str:
        if name in environment:
            return environment[name]
        if name in file_values:
            return file_values[name]
        return default

    return Settings(
        host=_parse_host(resolve(HOST_VARIABLE, DEFAULT_HOST)),
        port=_parse_port(resolve(PORT_VARIABLE, DEFAULT_PORT)),
        database_path=_parse_database_path(
            resolve(DATABASE_PATH_VARIABLE, DEFAULT_DATABASE_PATH)
        ),
    )
