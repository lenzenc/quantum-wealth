# Import all models here so that SQLModel.metadata is fully populated
# before Alembic autogenerate or the engine creates tables.
# Order matters: referenced tables must be imported before tables that FK to them.
# Address → Firm → Practice → Advisor
from app.models.address import Address  # noqa: F401
from app.models.firm import Firm  # noqa: F401
from app.models.practice import Practice  # noqa: F401
from app.models.advisor import Advisor  # noqa: F401

__all__ = ["Address", "Firm", "Practice", "Advisor"]
