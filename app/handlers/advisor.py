import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.database import get_session
from app.handlers.schemas.advisor import (
    AdvisorCreate,
    AdvisorRead,
    AdvisorStatusFilter,
    AdvisorUpdate,
)
from app.handlers.schemas.pagination import Page, PaginationParams
from app.models.advisor import Advisor
from app.models.enums import AdvisorStatus
from app.services.advisor import AdvisorService

router = APIRouter(prefix="/advisors", tags=["advisors"])


def _service(session: AsyncSession = Depends(get_session)) -> AdvisorService:
    return AdvisorService(session)


@router.post("", response_model=AdvisorRead, status_code=status.HTTP_201_CREATED)
async def create_advisor(
    data: AdvisorCreate,
    service: AdvisorService = Depends(_service),
) -> AdvisorRead:
    advisor = Advisor(**data.model_dump())
    created = await service.create(advisor)
    return AdvisorRead.model_validate(created)


@router.get("", response_model=Page[AdvisorRead])
async def list_advisors(
    pagination: PaginationParams = Depends(),
    status_filter: AdvisorStatusFilter = Query(
        default=AdvisorStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    firm_id: Optional[uuid.UUID] = Query(
        default=None,
        description="Filter by firm.",
    ),
    practice_id: Optional[uuid.UUID] = Query(
        default=None,
        description="Filter by practice.",
    ),
    service: AdvisorService = Depends(_service),
) -> Page[AdvisorRead]:
    domain_status = AdvisorStatus(status_filter.value)
    advisors, total = await service.list(
        limit=pagination.limit,
        offset=pagination.offset,
        status=domain_status,
        firm_id=firm_id,
        practice_id=practice_id,
    )
    return Page(
        items=[AdvisorRead.model_validate(a) for a in advisors],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{advisor_id}", response_model=AdvisorRead)
async def get_advisor(
    advisor_id: uuid.UUID,
    status_filter: AdvisorStatusFilter = Query(
        default=AdvisorStatusFilter.ACTIVE,
        alias="status",
        description="Filter by operational status. Defaults to Active.",
    ),
    service: AdvisorService = Depends(_service),
) -> AdvisorRead:
    domain_status = AdvisorStatus(status_filter.value)
    return AdvisorRead.model_validate(await service.get(advisor_id, domain_status))


@router.put("/{advisor_id}", response_model=AdvisorRead)
async def update_advisor(
    advisor_id: uuid.UUID,
    data: AdvisorUpdate,
    service: AdvisorService = Depends(_service),
) -> AdvisorRead:
    updated = await service.update(advisor_id, data.model_dump())
    return AdvisorRead.model_validate(updated)
