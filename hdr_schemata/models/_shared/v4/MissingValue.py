import typing
from typing import List, Optional
from pydantic import BaseModel, Field, RootModel, constr
from hdr_schemata.definitions.HDRUK import *

from .annotations import annotations

an = annotations.missingValue

FieldPath = constr(pattern=r"^[A-Za-z][A-Za-z0-9]*(\.[A-Za-z][A-Za-z0-9]*)*$", max_length=255)


class MissingValue(BaseModel):
    class Config:
        extra = "forbid"

    field: FieldPath = Field(..., **an.field.__dict__)

    reason: MissingValueReason = Field(..., **an.reason.__dict__)


def _section_model(annotation) -> Optional[type]:
    """The nested section model a field holds, unwrapping Optional; None for leaf fields."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return None if issubclass(annotation, RootModel) else annotation
    if typing.get_origin(annotation) is typing.Union:
        for arg in typing.get_args(annotation):
            found = _section_model(arg)
            if found:
                return found
    return None


def check_missing_values(record: BaseModel, missing: Optional[List[MissingValue]]) -> None:
    """Each listed field must exist in the model, be listed once, and be absent from the record."""
    seen = set()
    for entry in missing or []:
        if entry.field in seen:
            raise ValueError(f"missingValues lists {entry.field} more than once")
        seen.add(entry.field)

        model, value = type(record), record
        for part in entry.field.split("."):
            if model is None or part not in model.model_fields:
                raise ValueError(f"missingValues names {entry.field}, which is not a field")
            if value is not None:
                value = getattr(value, part)
            model = _section_model(model.model_fields[part].annotation)

        if value is not None:
            raise ValueError(f"missingValues lists {entry.field}, but it has a value")
