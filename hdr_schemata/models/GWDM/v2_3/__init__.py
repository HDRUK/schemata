import json
from typing import List, Optional
from pydantic import Field, model_validator

from hdr_schemata.definitions.HDRUK import RecordType
from hdr_schemata.models.GWDM.v2_2 import Gwdm22

from .CaseStudy import CaseStudy
from .CohortBiobank import CohortBiobank
from hdr_schemata.models._shared.v4.MissingValue import MissingValue, check_missing_values
from .Linkage import Linkage
from .Population import Population
from .Required import Required

from .annotations import annotations as an

# Each extension block is present exactly when the record is of its type.
EXTENSION_RECORD_TYPES = {
    "crocod": RecordType.CASE_STUDY,
    "abpi": RecordType.COHORT_BIOBANK,
}


class Gwdm23(Gwdm22):
    required: Required = Field(
        ..., description=Gwdm22.model_fields["required"].description,
        title=Gwdm22.model_fields["required"].title,
    )

    linkage: Optional[Linkage] = Field(
        None, description=Gwdm22.model_fields["linkage"].description,
        title=Gwdm22.model_fields["linkage"].title,
    )

    population: Optional[Population] = Field(
        None, description=an.population.description, title=an.population.title
    )

    crocod: Optional[CaseStudy] = Field(
        None, description=an.crocod.description, title=an.crocod.title
    )

    abpi: Optional[CohortBiobank] = Field(
        None, description=an.abpi.description, title=an.abpi.title
    )

    missingValues: Optional[List[MissingValue]] = Field(
        None, description=an.missingValues.description, title=an.missingValues.title
    )

    @model_validator(mode="after")
    def extension_matches_record_type(self):
        for field, record_type in EXTENSION_RECORD_TYPES.items():
            is_type = self.required.recordType == record_type
            present = getattr(self, field) is not None
            if is_type and not present:
                raise ValueError(
                    f"required.recordType is {record_type.value} but {field} is missing"
                )
            if present and not is_type:
                raise ValueError(
                    f"{field} is set but required.recordType is not {record_type.value}"
                )
        return self

    @model_validator(mode="after")
    def missing_values_are_absent(self):
        check_missing_values(self, self.missingValues)
        return self

    @classmethod
    def save_schema(cls, location: str = "./2.3/schema.json") -> None:
        with open(location, "w") as f:
            json.dump(cls.model_json_schema(), f, indent=6)
