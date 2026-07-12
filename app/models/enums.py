from enum import Enum


class FirmType(str, Enum):
    RIA = "RIA"
    BROKER_DEALER = "Broker-Dealer"
    HYBRID = "Hybrid"
    BANK = "Bank"
    INSURANCE = "Insurance"
    FAMILY_OFFICE = "Family Office"
    OTHER = "Other"


class FirmStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    ARCHIVED = "Archived"
