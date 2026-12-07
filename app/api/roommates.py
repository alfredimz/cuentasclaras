"""Rutas de roomies."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_session
from app.api.error_handlers import error_responses
from app.schemas import IdText, RoommateCreate, RoommateList, RoommateRead, RoommateUpdate
from app.services import roommates as roommate_service

router = APIRouter(prefix="/roommates", tags=["Roomies"])

SessionDependency = Annotated[Session, Depends(get_session)]


@router.get(
    "",
    response_model=RoommateList,
    summary="Lista de roomies",
    description="Devuelve todos los roomies, ordenados por identificador ascendente.",
    response_description="Lista de roomies.",
)
def list_roommates(session: SessionDependency):
    return roommate_service.list_roommates(session)


@router.post(
    "",
    response_model=RoommateRead,
    status_code=201,
    summary="Alta de roomie",
    description="Da de alta un roomie con un nombre único, sin distinguir mayúsculas.",
    response_description="Roomie creado.",
    responses=error_responses(409, 422),
)
def create_roommate(payload: RoommateCreate, session: SessionDependency):
    return roommate_service.create_roommate(session, payload.name)


@router.patch(
    "/{roommate_id}",
    response_model=RoommateRead,
    summary="Cambio de nombre",
    description="Cambia el nombre de un roomie.",
    response_description="Roomie con el nombre nuevo.",
    responses=error_responses(404, 409, 422),
)
def rename_roommate(
    roommate_id: IdText, payload: RoommateUpdate, session: SessionDependency
):
    return roommate_service.rename_roommate(session, roommate_id, payload.name)


@router.delete(
    "/{roommate_id}",
    status_code=204,
    response_class=Response,
    summary="Eliminación de roomie",
    description="Elimina de forma definitiva un roomie que no tenga gastos ni pagos.",
    response_description="Roomie eliminado; la respuesta no tiene cuerpo.",
    responses=error_responses(404, 409, 422),
)
def delete_roommate(roommate_id: IdText, session: SessionDependency):
    roommate_service.delete_roommate(session, roommate_id)
    return Response(status_code=204)
