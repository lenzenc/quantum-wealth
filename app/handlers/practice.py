import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.handlers.schemas.advisor import AdvisorRead, AdvisorStatusFilter
from app.handlers.schemas.pagination import Page, PaginationParams
from app.handlers.schemas.practice import (
    PracticeCreate,
    PracticeRead,
    PracticeStatusFilter,
    PracticeUpdate,
)
from app.models.address import Address
from app.models.enums import AdvisorStatus, PracticeStatus
from app.models.practice import Practice
from app.services.advisor import AdvisorService
from app.services.practice import PracticeService

router = APIRouter(prefix="/practices", tags=["practices"])


def _service(session: AsyncSession = Depends(get_session)) -> PracticeService:
    return PracticeService(session)


@router.post("", response_model=PracticeRead, status_code=status.HTTP_201_CREATED)
async def create_practice(
    data: PracticeCreate,
    service: PracticeService = Depends(_service),
) -> PracticeRead:
    office_address = Address(**data.office_address.model_dump()) if data.office_address else None
    practice = Practice(**data.model_dump(exclude={"office_address"}), office_address=office_address)
    created = await service.create(practice)
    return PracticeRead.model_validate(created)


@router.get("", response_model=Page[PracticeRead])
async def list_practices(
    pagination: PaginationParams = Depends(),
    status_filter: PracticeStatusFilter = Query(
        default=PracticeStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    firm_id: Optional[uuid.UUID] = Query(
        default=None,
        description="Filter by firm.",
    ),
    service: PracticeService = Depends(_service),
) -> Page[PracticeRead]:
    domain_status = PracticeStatus(status_filter.value)
    practices, total = await service.list(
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


@router.get("/{practice_id}", response_model=PracticeRead)
async def get_practice(
    practice_id: uuid.UUID,
    status_filter: PracticeStatusFilter = Query(
        default=PracticeStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    service: PracticeService = Depends(_service),
) -> PracticeRead:
    domain_status = PracticeStatus(status_filter.value)
    return PracticeRead.model_validate(await service.get(practice_id, domain_status))


@router.put("/{practice_id}", response_model=PracticeRead)
async def update_practice(
    practice_id: uuid.UUID,
    data: PracticeUpdate,
    service: PracticeService = Depends(_service),
) -> PracticeRead:
    updated = await service.update(practice_id, data.model_dump())
    return PracticeRead.model_validate(updated)


# ---------------------------------------------------------------------------
# Relationship traversal — collection route (read-only, filtered listing)
# Canonical item route remains at /advisors/{id}.
# An unknown practice_id returns an empty page, not a 404 (filtered listing).
# ---------------------------------------------------------------------------

@router.get("/{practice_id}/advisors", response_model=Page[AdvisorRead])
async def list_practice_advisors(
    practice_id: uuid.UUID,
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
        practice_id=practice_id,
    )
    return Page(
        items=[AdvisorRead.model_validate(a) for a in advisors],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )
