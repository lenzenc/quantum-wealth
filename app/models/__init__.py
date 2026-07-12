# Import all models here so that SQLModel.metadata is fully populated
# before Alembic autogenerate or the engine creates tables.
from app.models.firm import Firm  # noqa: F401

__all__ = ["Firm"]
