import uuid
from typing import Any, Optional

from sqlalchemy import func, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.address import Address
from app.models.enums import PracticeStatus
from app.models.firm import Firm
from app.models.practice import Practice


class PracticeService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, practice: Practice) -> Practice:
        await self._require_firm(practice.firm_id)
        self.session.add(practice)
        await self.session.commit()
        return await self._get_or_raise(practice.id)

    async def get(self, practice_id: uuid.UUID, status: PracticeStatus) -> Practice:
        result = await self.session.exec(
            select(Practice).where(
                Practice.id == practice_id, Practice.status == status
            )
        )
        practice: Optional[Practice] = result.one_or_none()
        if practice is None:
            raise NotFoundError(f"Practice {practice_id} not found")
        return practice

    async def list(
        self,
        limit: int,
        offset: int,
        status: PracticeStatus,
        firm_id: Optional[uuid.UUID] = None,
    ) -> tuple[list[Practice], int]:
        filters = [Practice.status == status]
        if firm_id is not None:
            filters.append(Practice.firm_id == firm_id)

        count_result = await self.session.exec(
            select(func.count()).select_from(Practice).where(*filters)
        )
        total: int = count_result.one()

        result = await self.session.exec(
            select(Practice)
            .where(*filters)
            .order_by(Practice.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.all()), total

    async def update(self, practice_id: uuid.UUID, changes: dict[str, Any]) -> Practice:
        practice = await self._get_or_raise(practice_id)

        if "firm_id" in changes:
            await self._require_firm(changes["firm_id"])

        # Split the nested optional address dict out before the flat setattr loop.
        has_address_change = "office_address" in changes
        new_address_data: Optional[dict[str, Any]] = changes.pop("office_address", None)

        for field, value in changes.items():
            setattr(practice, field, value)

        if has_address_change:
            existing = practice.office_address
            if new_address_data is None:
                # Clear + delete the orphaned address row.
                if existing is not None:
                    practice.office_address = None
                    await self.session.delete(existing)
            elif existing is not None:
                # Update the existing address row in place.
                for field, value in new_address_data.items():
                    setattr(existing, field, value)
            else:
                # Create a new address row and attach it.
                practice.office_address = Address(**new_address_data)

        self.session.add(practice)
        await self.session.commit()
        return await self._get_or_raise(practice_id)

    async def _get_or_raise(self, practice_id: uuid.UUID) -> Practice:
        """Internal fetch by id only — no status filter.

        Used by create (re-fetch), update, and delete so that write operations
        work on any status, including Archived.
        """
        result = await self.session.exec(
            select(Practice).where(Practice.id == practice_id)
        )
        practice: Optional[Practice] = result.one_or_none()
        if practice is None:
            raise NotFoundError(f"Practice {practice_id} not found")
        return practice

    async def _require_firm(self, firm_id: uuid.UUID) -> None:
        """Raise NotFoundError if the referenced firm does not exist."""
        result = await self.session.exec(select(Firm).where(Firm.id == firm_id))
        if result.one_or_none() is None:
            raise NotFoundError(f"Firm {firm_id} not found")
