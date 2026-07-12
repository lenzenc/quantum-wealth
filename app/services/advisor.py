import uuid
from typing import Any, Optional

from sqlalchemy import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.advisor import Advisor
from app.models.enums import AdvisorStatus
from app.models.firm import Firm
from app.models.practice import Practice


class AdvisorService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, advisor: Advisor) -> Advisor:
        await self._require_firm(advisor.firm_id)
        if advisor.practice_id is not None:
            await self._require_practice(advisor.practice_id)
        self.session.add(advisor)
        await self.session.commit()
        return await self._get_or_raise(advisor.id)

    async def get(self, advisor_id: uuid.UUID, status: AdvisorStatus) -> Advisor:
        result = await self.session.exec(
            select(Advisor).where(Advisor.id == advisor_id, Advisor.status == status)
        )
        advisor: Optional[Advisor] = result.one_or_none()
        if advisor is None:
            raise NotFoundError(f"Advisor {advisor_id} not found")
        return advisor

    async def list(
        self,
        limit: int,
        offset: int,
        status: AdvisorStatus,
        firm_id: Optional[uuid.UUID] = None,
        practice_id: Optional[uuid.UUID] = None,
    ) -> tuple[list[Advisor], int]:
        filters = [Advisor.status == status]
        if firm_id is not None:
            filters.append(Advisor.firm_id == firm_id)
        if practice_id is not None:
            filters.append(Advisor.practice_id == practice_id)

        count_result = await self.session.exec(
            select(func.count()).select_from(Advisor).where(*filters)
        )
        total: int = count_result.one()

        result = await self.session.exec(
            select(Advisor)
            .where(*filters)
            .order_by(Advisor.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.all()), total

    async def update(self, advisor_id: uuid.UUID, changes: dict[str, Any]) -> Advisor:
        advisor = await self._get_or_raise(advisor_id)

        if "firm_id" in changes:
            await self._require_firm(changes["firm_id"])
        if "practice_id" in changes and changes["practice_id"] is not None:
            await self._require_practice(changes["practice_id"])

        for field, value in changes.items():
            setattr(advisor, field, value)

        self.session.add(advisor)
        await self.session.commit()
        return await self._get_or_raise(advisor_id)

    async def _get_or_raise(self, advisor_id: uuid.UUID) -> Advisor:
        """Internal fetch by id only — no status filter.

        Used by create (re-fetch), update, and delete so that write operations
        work on any status, including Archived.
        """
        result = await self.session.exec(select(Advisor).where(Advisor.id == advisor_id))
        advisor: Optional[Advisor] = result.one_or_none()
        if advisor is None:
            raise NotFoundError(f"Advisor {advisor_id} not found")
        return advisor

    async def _require_firm(self, firm_id: uuid.UUID) -> None:
        """Raise NotFoundError if the referenced firm does not exist."""
        result = await self.session.exec(select(Firm).where(Firm.id == firm_id))
        if result.one_or_none() is None:
            raise NotFoundError(f"Firm {firm_id} not found")

    async def _require_practice(self, practice_id: uuid.UUID) -> None:
        """Raise NotFoundError if the referenced practice does not exist."""
        result = await self.session.exec(
            select(Practice).where(Practice.id == practice_id)
        )
        if result.one_or_none() is None:
            raise NotFoundError(f"Practice {practice_id} not found")
