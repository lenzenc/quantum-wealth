from fastapi import APIRouter

from app.handlers.advisor import router as advisor_router
from app.handlers.firm import router as firm_router
from app.handlers.practice import router as practice_router

api_router = APIRouter()
api_router.include_router(firm_router)
api_router.include_router(practice_router)
api_router.include_router(advisor_router)
