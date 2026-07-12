import uuid

from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.handlers.schemas.firm import FirmCreate, FirmRead, FirmUpdate
from app.handlers.schemas.pagination import Page, PaginationParams
from app.services.firm import FirmService

router = APIRouter(prefix="/firms", tags=["firms"])


def _service(session: AsyncSession = Depends(get_session)) -> FirmService:
    return FirmService(session)


@router.post("", response_model=FirmRead, status_code=status.HTTP_201_CREATED)
async def create_firm(
    data: FirmCreate,
    service: FirmService = Depends(_service),
) -> FirmRead:
    return await service.create(data)


@router.get("", response_model=Page[FirmRead])
async def list_firms(
    pagination: PaginationParams = Depends(),
    service: FirmService = Depends(_service),
) -> Page[FirmRead]:
    items, total = await service.list(limit=pagination.limit, offset=pagination.offset)
    return Page(items=items, total=total, limit=pagination.limit, offset=pagination.offset)


@router.get("/{firm_id}", response_model=FirmRead)
async def get_firm(
    firm_id: uuid.UUID,
    service: FirmService = Depends(_service),
) -> FirmRead:
    return await service.get(firm_id)


@router.patch("/{firm_id}", response_model=FirmRead)
async def update_firm(
    firm_id: uuid.UUID,
    data: FirmUpdate,
    service: FirmService = Depends(_service),
) -> FirmRead:
    return await service.update(firm_id, data)


@router.delete("/{firm_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_firm(
    firm_id: uuid.UUID,
    service: FirmService = Depends(_service),
) -> None:
    await service.delete(firm_id)
