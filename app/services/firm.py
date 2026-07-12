import uuid
from typing import Any, Optional

from sqlalchemy import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.enums import FirmStatus
from app.models.firm import Firm


class FirmService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, firm: Firm) -> Firm:
        self.session.add(firm)
        await self.session.commit()
        # Re-fetch so the selectin-loaded address is present on the returned instance.
        return await self._get_or_raise(firm.id)

    async def get(self, firm_id: uuid.UUID, status: FirmStatus) -> Firm:
        result = await self.session.exec(
            select(Firm).where(Firm.id == firm_id, Firm.status == status)
        )
        firm: Optional[Firm] = result.one_or_none()
        if firm is None:
            raise NotFoundError(f"Firm {firm_id} not found")
        return firm

    async def list(
        self, limit: int, offset: int, status: FirmStatus
    ) -> tuple[list[Firm], int]:
        count_result = await self.session.exec(
            select(func.count()).select_from(Firm).where(Firm.status == status)
        )
        total: int = count_result.one()

        result = await self.session.exec(
            select(Firm)
            .where(Firm.status == status)
            .order_by(Firm.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.all()), total

    async def update(self, firm_id: uuid.UUID, changes: dict[str, Any]) -> Firm:
        firm = await self._get_or_raise(firm_id)

        # Split the nested address dict from the flat firm columns.
        address_changes: dict[str, Any] = changes.pop("address", {})

        for field, value in changes.items():
            setattr(firm, field, value)

        for field, value in address_changes.items():
            setattr(firm.address, field, value)

        self.session.add(firm)
        await self.session.commit()
        # Re-fetch to get a freshly selectin-loaded address.
        return await self._get_or_raise(firm_id)

    async def delete(self, firm_id: uuid.UUID) -> None:
        firm = await self._get_or_raise(firm_id)
        await self.session.delete(firm)
        await self.session.commit()

    async def _get_or_raise(self, firm_id: uuid.UUID) -> Firm:
        """Internal fetch by id only — no status filter.

        Used by create (re-fetch), update, and delete so that write operations
        work on any status, including Archived.
        """
        result = await self.session.exec(select(Firm).where(Firm.id == firm_id))
        firm: Optional[Firm] = result.one_or_none()
        if firm is None:
            raise NotFoundError(f"Firm {firm_id} not found")
        return firm
