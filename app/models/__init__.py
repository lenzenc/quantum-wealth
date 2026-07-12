# Import all models here so that SQLModel.metadata is fully populated
# before Alembic autogenerate or the engine creates tables.
# Address must be imported before Firm (Firm.address_id is a FK to address).
from app.models.address import Address  # noqa: F401
from app.models.firm import Firm  # noqa: F401

__all__ = ["Address", "Firm"]
