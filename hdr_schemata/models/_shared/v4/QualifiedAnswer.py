from typing import Optional
from pydantic import BaseModel, Field
from hdr_schemata.definitions.HDRUK import *

from .annotations import annotations

an = annotations.qualifiedAnswer


class QualifiedAnswer(BaseModel):
    """A Yes/No/Uncertain answer plus the supporting text it was taken from."""

    class Config:
        extra = "forbid"

    answer: Optional[YesNoUncertain] = Field(None, **an.answer.__dict__)

    detail: Optional[RichText] = Field(None, **an.detail.__dict__)
