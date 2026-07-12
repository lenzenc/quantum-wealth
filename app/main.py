from fastapi import FastAPI

from app.core.config import settings
from app.handlers import api_router

app = FastAPI(
    title="Quantum Wealth API",
    description="AI-native platform for Financial Advisors",
    version="0.1.0",
)

app.include_router(api_router, prefix=settings.api_prefix)
