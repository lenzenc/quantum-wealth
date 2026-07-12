import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.handlers.schemas.advisor import AdvisorRead, AdvisorStatusFilter
from app.handlers.schemas.firm import FirmCreate, FirmRead, FirmStatusFilter, FirmUpdate
from app.handlers.schemas.pagination import Page, PaginationParams
from app.handlers.schemas.practice import PracticeRead, PracticeStatusFilter
from app.models.address import Address
from app.models.enums import AdvisorStatus, FirmStatus, PracticeStatus
from app.models.firm import Firm
from app.services.advisor import AdvisorService
from app.services.firm import FirmService
from app.services.practice import PracticeService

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
    status_filter: FirmStatusFilter = Query(
        default=FirmStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    service: FirmService = Depends(_service),
) -> Page[FirmRead]:
    domain_status = FirmStatus(status_filter.value)
    firms, total = await service.list(
        limit=pagination.limit,
        offset=pagination.offset,
        status=domain_status,
    )
    return Page(
        items=[FirmRead.model_validate(f) for f in firms],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{firm_id}", response_model=FirmRead)
async def get_firm(
    firm_id: uuid.UUID,
    status_filter: FirmStatusFilter = Query(
        default=FirmStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    service: FirmService = Depends(_service),
) -> FirmRead:
    domain_status = FirmStatus(status_filter.value)
    return FirmRead.model_validate(await service.get(firm_id, domain_status))


@router.put("/{firm_id}", response_model=FirmRead)
async def update_firm(
    firm_id: uuid.UUID,
    data: FirmUpdate,
    service: FirmService = Depends(_service),
) -> FirmRead:
    updated = await service.update(firm_id, data.model_dump())
    return FirmRead.model_validate(updated)


# ---------------------------------------------------------------------------
# Relationship traversal — collection routes (read-only, filtered listings)
# Canonical item routes remain at /practices/{id} and /advisors/{id}.
# An unknown firm_id returns an empty page, not a 404 (filtered listing).
# ---------------------------------------------------------------------------

@router.get("/{firm_id}/practices", response_model=Page[PracticeRead])
async def list_firm_practices(
    firm_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    status_filter: PracticeStatusFilter = Query(
        default=PracticeStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    session: AsyncSession = Depends(get_session),
) -> Page[PracticeRead]:
    domain_status = PracticeStatus(status_filter.value)
    practices, total = await PracticeService(session).list(
        limit=pagination.limit,
        offset=pagination.offset,
        status=domain_status,
        firm_id=firm_id,
    )
    return Page(
        items=[PracticeRead.model_validate(p) for p in practices],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{firm_id}/advisors", response_model=Page[AdvisorRead])
async def list_firm_advisors(
    firm_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    status_filter: AdvisorStatusFilter = Query(
        default=AdvisorStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    session: AsyncSession = Depends(get_session),
) -> Page[AdvisorRead]:
    domain_status = AdvisorStatus(status_filter.value)
    advisors, total = await AdvisorService(session).list(
        limit=pagination.limit,
        offset=pagination.offset,
        status=domain_status,
        firm_id=firm_id,
    )
    return Page(
        items=[AdvisorRead.model_validate(a) for a in advisors],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


