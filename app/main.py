from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.handlers import api_router

app = FastAPI(
    title="Quantum Wealth API",
    description="AI-native platform for Financial Advisors",
    version="0.1.0",
)


@app.exception_handler(NotFoundError)
async def _handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


app.include_router(api_router, prefix=settings.api_prefix)
