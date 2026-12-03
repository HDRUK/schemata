from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field, constr
from hdr_schemata.definitions.HDRUK import *

from hdr_schemata.models._shared.v4.QualifiedAnswer import QualifiedAnswer

from .annotations import annotations

an = annotations


class Identification(BaseModel):
    class Config:
        extra = "forbid"

    name: TwoHundredFiftyFiveCharacters = Field(..., **an.identification.name.__dict__)

    acronym: Optional[constr(min_length=1, max_length=100)] = Field(
        None, **an.identification.acronym.__dict__
    )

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


class FundingAndGovernance(BaseModel):
    class Config:
        extra = "forbid"

    fundingSourceType: Optional[FundingSourceTypes] = Field(
        None, **an.fundingAndGovernance.fundingSourceType.__dict__
    )

    currentFunders: Optional[RichText] = Field(
        None, **an.fundingAndGovernance.currentFunders.__dict__
    )

    fundingTimeline: Optional[RichText] = Field(
        None, **an.fundingAndGovernance.fundingTimeline.__dict__
    )

    sampleGovernance: Optional[RichText] = Field(
        None, **an.fundingAndGovernance.sampleGovernance.__dict__
    )


class DiseaseAreaSamplesAndData(BaseModel):
    class Config:
        extra = "forbid"

    therapeuticArea: Optional[RichText] = Field(
        None, **an.diseaseAreaSamplesAndData.therapeuticArea.__dict__
    )

    therapeuticAreaFocus: Optional[RichText] = Field(
        None, **an.diseaseAreaSamplesAndData.therapeuticAreaFocus.__dict__
    )

    sampleTypes: Optional[RichText] = Field(
        None, **an.diseaseAreaSamplesAndData.sampleTypes.__dict__
    )

    clinicalDataTypes: Optional[RichText] = Field(
        None, **an.diseaseAreaSamplesAndData.clinicalDataTypes.__dict__
    )

    supplementaryData: Optional[RichText] = Field(
        None, **an.diseaseAreaSamplesAndData.supplementaryData.__dict__
    )

    other: Optional[RichText] = Field(None, **an.diseaseAreaSamplesAndData.other.__dict__)


class ConsentAndAccess(BaseModel):
    class Config:
        extra = "forbid"

    consentModel: Optional[RichText] = Field(
        None, **an.consentAndAccess.consentModel.__dict__
    )

    accessModel: Optional[RichText] = Field(None, **an.consentAndAccess.accessModel.__dict__)

    industryAccessibility: Optional[QualifiedAnswer] = Field(
        None, **an.consentAndAccess.industryAccessibility.__dict__
    )

    dataLinkage: Optional[QualifiedAnswer] = Field(
        None, **an.consentAndAccess.dataLinkage.__dict__
    )

    dataLinkageTypes: Optional[RichText] = Field(
        None, **an.consentAndAccess.dataLinkageTypes.__dict__
    )

    other: Optional[RichText] = Field(None, **an.consentAndAccess.other.__dict__)
