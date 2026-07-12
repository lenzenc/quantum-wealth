class DomainError(Exception):
    """Base for protocol-agnostic domain errors raised by the service layer."""


class NotFoundError(DomainError):
    """A requested record does not exist."""
