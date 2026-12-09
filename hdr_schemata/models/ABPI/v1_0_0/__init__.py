import json
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, conint, model_validator
from hdr_schemata.definitions.HDRUK import *

from hdr_schemata.models._shared.v4.EntityReference import EntityReference
from hdr_schemata.models._shared.v4.MissingValue import MissingValue, check_missing_values

from .Sections import (
    ConsentAndAccess,
    DiseaseAreaSamplesAndData,
    FundingAndGovernance,
    Identification,
)

from .annotations import annotations as an


class Abpi100(BaseModel):
    class Config:
        extra = "forbid"

    id: Optional[conint(ge=1)] = Field(None, **an.id.__dict__)

    pid: OneHundredFiftyCharacters = Field(..., **an.pid.__dict__)

    version: Semver = Field(..., **an.version.__dict__)

    issued: datetime = Field(..., **an.issued.__dict__)

    modified: datetime = Field(..., **an.modified.__dict__)

    identification: Identification = Field(
        ..., title=an.identification.title, description=an.identification.description
    )

    fundingAndGovernance: Optional[FundingAndGovernance] = Field(
        None,
        title=an.fundingAndGovernance.title,
        description=an.fundingAndGovernance.description,
    )

    diseaseAreaSamplesAndData: Optional[DiseaseAreaSamplesAndData] = Field(
        None,
        title=an.diseaseAreaSamplesAndData.title,
        description=an.diseaseAreaSamplesAndData.description,
    )

    consentAndAccess: Optional[ConsentAndAccess] = Field(
        None, title=an.consentAndAccess.title, description=an.consentAndAccess.description
    )

    notes: Optional[RichText] = Field(None, **an.notes.__dict__)

    links: Optional[List[EntityReference]] = Field(None, **an.links.__dict__)

    missingValues: Optional[List[MissingValue]] = Field(None, **an.missingValues.__dict__)

    @model_validator(mode="after")
    def missing_values_are_absent(self):
        check_missing_values(self, self.missingValues)
        return self

    @classmethod
    def save_schema(cls, location="./1.0.0/schema.json"):
        with open(location, "w") as f:
            json.dump(cls.model_json_schema(), f, indent=6)
