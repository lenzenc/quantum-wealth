import uuid
from typing import Any, Optional

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.firm import Firm


class FirmService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, firm: Firm) -> Firm:
        self.session.add(firm)
        await self.session.commit()
        # Re-fetch so the selectin-loaded address is present on the returned instance.
        return await self._get_or_404(firm.id)

    async def get(self, firm_id: uuid.UUID) -> Firm:
        return await self._get_or_404(firm_id)

    async def list(self, limit: int, offset: int) -> tuple[list[Firm], int]:
        count_result = await self.session.exec(select(func.count()).select_from(Firm))
        total: int = count_result.one()

        result = await self.session.exec(
            select(Firm).order_by(Firm.created_at.desc()).offset(offset).limit(limit)
        )
        return list(result.all()), total

    async def update(self, firm_id: uuid.UUID, changes: dict[str, Any]) -> Firm:
        firm = await self._get_or_404(firm_id)

        # Split the nested address dict from the flat firm columns.
        address_changes: dict[str, Any] = changes.pop("address", {})

        for field, value in changes.items():
            setattr(firm, field, value)

        for field, value in address_changes.items():
            setattr(firm.address, field, value)

        self.session.add(firm)
        await self.session.commit()
        # Re-fetch to get a freshly selectin-loaded address.
        return await self._get_or_404(firm_id)

    async def delete(self, firm_id: uuid.UUID) -> None:
        firm = await self._get_or_404(firm_id)
        await self.session.delete(firm)
        await self.session.commit()

    async def _get_or_404(self, firm_id: uuid.UUID) -> Firm:
        result = await self.session.exec(select(Firm).where(Firm.id == firm_id))
        firm: Optional[Firm] = result.one_or_none()
        if firm is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Firm {firm_id} not found",
            )
        return firm
