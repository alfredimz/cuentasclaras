"""Capa de API: rutas de FastAPI agrupadas en un único enrutador."""

from fastapi import APIRouter

from app.api import balances, expenses, health, payments, roommates, summary

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(roommates.router)
api_router.include_router(expenses.router)
api_router.include_router(payments.router)
api_router.include_router(balances.router)
api_router.include_router(summary.router)
