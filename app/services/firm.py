import uuid
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.firm import Firm
from app.handlers.schemas.firm import FirmCreate, FirmRead, FirmUpdate


class FirmService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: FirmCreate) -> FirmRead:
        firm = Firm(**data.model_dump())
        self.session.add(firm)
        await self.session.commit()
        await self.session.refresh(firm)
        return FirmRead.model_validate(firm)

    async def get(self, firm_id: uuid.UUID) -> FirmRead:
        firm = await self._get_or_404(firm_id)
        return FirmRead.model_validate(firm)

    async def list(
        self,
        limit: int,
        offset: int,
    ) -> tuple[list[FirmRead], int]:
        count_result = await self.session.exec(select(func.count()).select_from(Firm))
        total: int = count_result.one()

        result = await self.session.exec(
            select(Firm).order_by(Firm.created_at.desc()).offset(offset).limit(limit)
        )
        firms = result.all()
        return [FirmRead.model_validate(f) for f in firms], total

    async def update(self, firm_id: uuid.UUID, data: FirmUpdate) -> FirmRead:
        firm = await self._get_or_404(firm_id)
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(firm, field, value)
        self.session.add(firm)
        await self.session.commit()
        await self.session.refresh(firm)
        return FirmRead.model_validate(firm)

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
