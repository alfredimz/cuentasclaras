"""Reloj inyectable.

Un reloj es una función sin argumentos que devuelve la fecha de hoy. Los
servicios lo reciben como argumento y nunca consultan la fecha del sistema por
su cuenta, de modo que una prueba puede sustituirlo por una fecha fija.
"""

from __future__ import annotations

import datetime
from collections.abc import Callable

Clock = Callable[[], datetime.date]


def system_today() -> datetime.date:
    """Fecha local del equipo en el que se ejecuta el servidor."""
    return datetime.date.today()
