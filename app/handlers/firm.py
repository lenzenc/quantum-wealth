import uuid

from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.handlers.schemas.firm import FirmCreate, FirmRead, FirmUpdate
from app.handlers.schemas.pagination import Page, PaginationParams
from app.models.address import Address
from app.models.firm import Firm
from app.services.firm import FirmService

router = APIRouter(prefix="/firms", tags=["firms"])


def _service(session: AsyncSession = Depends(get_session)) -> FirmService:
    return FirmService(session)


@router.post("", response_model=FirmRead, status_code=status.HTTP_201_CREATED)
async def create_firm(
    data: FirmCreate,
    service: FirmService = Depends(_service),
) -> FirmRead:
    address = Address(**data.address.model_dump())
    firm = Firm(**data.model_dump(exclude={"address"}), address=address)
    created = await service.create(firm)
    return FirmRead.model_validate(created)


@router.get("", response_model=Page[FirmRead])
async def list_firms(
    pagination: PaginationParams = Depends(),
    service: FirmService = Depends(_service),
) -> Page[FirmRead]:
    firms, total = await service.list(limit=pagination.limit, offset=pagination.offset)
    return Page(
        items=[FirmRead.model_validate(f) for f in firms],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{firm_id}", response_model=FirmRead)
async def get_firm(
    firm_id: uuid.UUID,
    service: FirmService = Depends(_service),
) -> FirmRead:
    return FirmRead.model_validate(await service.get(firm_id))


@router.put("/{firm_id}", response_model=FirmRead)
async def update_firm(
    firm_id: uuid.UUID,
    data: FirmUpdate,
    service: FirmService = Depends(_service),
) -> FirmRead:
    updated = await service.update(firm_id, data.model_dump())
    return FirmRead.model_validate(updated)


@router.delete("/{firm_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_firm(
    firm_id: uuid.UUID,
    service: FirmService = Depends(_service),
) -> None:
    await service.delete(firm_id)
