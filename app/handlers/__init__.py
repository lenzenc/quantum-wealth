from fastapi import APIRouter

from app.handlers.firm import router as firm_router

api_router = APIRouter()
api_router.include_router(firm_router)
