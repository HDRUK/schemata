from enum import Enum
from typing import List

from pydantic import RootModel, field_validator


class FundingSourceType(Enum):
    PUBLIC = 'Public'
    CHARITY = 'Charity'
    PRIVATE = 'Private'
    UNCERTAIN = 'Uncertain'


class FundingSourceTypes(RootModel):
    root: List[FundingSourceType]

    @field_validator("root")
    @classmethod
    def distinct_and_uncertain_alone(cls, value):
        if not value:
            raise ValueError("at least one funding source type is required")
        if len(set(value)) != len(value):
            raise ValueError("funding source types must not repeat")
        if FundingSourceType.UNCERTAIN in value and len(value) > 1:
            raise ValueError("'Uncertain' cannot be combined with other funding source types")
        return value
