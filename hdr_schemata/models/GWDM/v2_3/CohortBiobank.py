from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field
from hdr_schemata.definitions.HDRUK import *

from hdr_schemata.models._shared.v4.EntityReference import EntityReference
from hdr_schemata.models._shared.v4.QualifiedAnswer import QualifiedAnswer
from hdr_schemata.models.ABPI.v1_0_0.Sections import (
    ConsentAndAccess,
    DiseaseAreaSamplesAndData,
    FundingAndGovernance,
)

from .annotations import annotations

an = annotations.abpi


class AbpiIdentification(BaseModel):
    """ABPI identification, less name and acronym, which live in summary."""

    class Config:
        extra = "forbid"

    contactPoints: Optional[List[EmailStr]] = Field(
        None, **an.identification.contactPoints.__dict__
    )

    participatingInstitutions: Optional[RichText] = Field(
        None, **an.identification.participatingInstitutions.__dict__
    )

    leadOrganisation: Optional[RichText] = Field(
        None, **an.identification.leadOrganisation.__dict__
    )

    geographicLocation: Optional[RichText] = Field(
        None, **an.identification.geographicLocation.__dict__
    )

    size: Optional[RichText] = Field(None, **an.identification.size.__dict__)

    followUp: Optional[QualifiedAnswer] = Field(None, **an.identification.followUp.__dict__)

    ehrLink: Optional[QualifiedAnswer] = Field(None, **an.identification.ehrLink.__dict__)

    other: Optional[RichText] = Field(None, **an.identification.other.__dict__)


class CohortBiobank(BaseModel):
    class Config:
        extra = "forbid"

    identification: Optional[AbpiIdentification] = Field(
        None, title=an.identification.title, description=an.identification.description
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
