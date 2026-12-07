"""Reglas comunes sobre identificadores para todos los servicios.

La base de datos guarda los identificadores como enteros de 64 bits. Un número
fuera de ese rango no puede corresponder a ningún registro, así que se trata
como inexistente sin llegar a consultarlo.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator

MIN_DATABASE_ID = -(2**63)
MAX_DATABASE_ID = 2**63 - 1

# SQLite limita el número de valores de una consulta; las búsquedas por
# identificador se hacen en lotes de este tamaño.
QUERY_BATCH_SIZE = 500


def is_storable_id(identifier: int) -> bool:
    """Indica si el identificador cabe en la base de datos."""
    return MIN_DATABASE_ID <= identifier <= MAX_DATABASE_ID


def storable_ids(identifiers: Iterable[int]) -> set[int]:
    """Devuelve, sin repetidos, los identificadores que caben en la base de datos."""
    return {identifier for identifier in identifiers if is_storable_id(identifier)}


def in_batches(identifiers: Iterable[int]) -> Iterator[list[int]]:
    """Parte los identificadores, ordenados, en lotes aptos para una consulta."""
    ordered = sorted(set(identifiers))
    for start in range(0, len(ordered), QUERY_BATCH_SIZE):
        yield ordered[start : start + QUERY_BATCH_SIZE]
