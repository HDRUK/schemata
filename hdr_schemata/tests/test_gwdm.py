import copy
import json

import pytest
from pydantic import ValidationError

from hdr_schemata.models.GWDM import Gwdm10, Gwdm22, Gwdm23


def get_metadata(model, version):
    metadata = json.load(open(f"../examples/{model}/{version}/example.json"))
    return metadata


def get_schema(model, version):
    metadata = json.load(open(f"../models/{model}/{version}/schema.json"))
    return metadata


class TestGwdm10:
    metadata = get_metadata("GWDM", "1.0")
    json_schema = get_schema("GWDM", "1.0")

    def test_validation(self):
        assert Gwdm10(**self.metadata) != None

    def test_json_schema(self):
        schema = Gwdm10.model_json_schema()
        expected_keys = [
            "$defs",
            "additionalProperties",
            "properties",
            "required",
            "title",
            "type",
        ]

        assert list(schema.keys()) == expected_keys
        assert schema == self.json_schema


class TestGwdm22:
    metadata = get_metadata("GWDM", "2.2")
    json_schema = get_schema("GWDM", "2.2")

    def test_validation(self):
        assert Gwdm22(**self.metadata) != None

    def test_json_schema(self):
        schema = Gwdm22.model_json_schema()
        expected_keys = [
            "$defs",
            "additionalProperties",
            "properties",
            "required",
            "title",
            "type",
        ]

        assert list(schema.keys()) == expected_keys
        assert schema == self.json_schema

    def test_duo_codes_and_patient_recontact_accepted(self):
        metadata = json.loads(json.dumps(self.metadata))
        metadata["accessibility"]["usage"]["duoCodes"] = "DUO:0000042"
        metadata["accessibility"]["usage"]["patientRecontact"] = "Yes"
        assert Gwdm22(**metadata) != None

    def test_dataset_without_new_fields_still_validates(self):
        metadata = json.loads(json.dumps(self.metadata))
        del metadata["accessibility"]["usage"]["duoCodes"]
        del metadata["accessibility"]["usage"]["patientRecontact"]
        assert Gwdm22(**metadata) != None

    def test_rejects_unknown_property_in_usage(self):
        # Usage has additionalProperties: false - confirms a typo'd/unsupported
        # field name fails loudly rather than being silently dropped.
        metadata = json.loads(json.dumps(self.metadata))
        metadata["accessibility"]["usage"]["notARealField"] = "x"
        try:
            Gwdm22(**metadata)
            assert False, "expected ValidationError for an unknown usage property"
        except ValidationError:
            pass


class TestGwdm23:
    metadata = get_metadata("GWDM", "2.3")
    json_schema = get_schema("GWDM", "2.3")

    def test_validation(self):
        assert Gwdm23(**self.metadata) != None

    def test_json_schema(self):
        schema = Gwdm23.model_json_schema()
        expected_keys = [
            "$defs",
            "additionalProperties",
            "properties",
            "required",
            "title",
            "type",
        ]

        assert list(schema.keys()) == expected_keys
        assert schema == self.json_schema

    def test_population_is_optional(self):
        metadata = {k: v for k, v in self.metadata.items() if k != "population"}
        assert Gwdm23(**metadata).population is None

    def test_dataset_record_type_defaults_to_dataset(self):
        dataset = Gwdm23(**self.metadata)
        assert dataset.required.recordType.value == "dataset"
        assert dataset.crocod is None


class TestGwdm23CaseStudy:
    metadata = json.load(open("../examples/GWDM/2.3/case_study.json"))

    def test_validation(self):
        assert Gwdm23(**self.metadata).required.recordType.value == "caseStudy"

    def test_case_study_without_crocod_is_rejected(self):
        metadata = {k: v for k, v in self.metadata.items() if k != "crocod"}
        try:
            Gwdm23(**metadata)
            assert False, "expected ValidationError for a case study without crocod"
        except ValidationError:
            pass

    def test_crocod_on_a_dataset_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["required"]["recordType"] = "dataset"
        try:
            Gwdm23(**metadata)
            assert False, "expected ValidationError for crocod on a dataset"
        except ValidationError:
            pass


class TestGwdm23CohortBiobank:
    metadata = json.load(open("../examples/GWDM/2.3/cohort_biobank.json"))

    def test_validation(self):
        assert Gwdm23(**self.metadata).required.recordType.value == "cohortBiobank"

    def test_cohort_biobank_without_abpi_is_rejected(self):
        metadata = {k: v for k, v in self.metadata.items() if k != "abpi"}
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_abpi_on_a_dataset_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["required"]["recordType"] = "dataset"
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_abpi_on_a_case_study_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["required"]["recordType"] = "caseStudy"
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_name_and_acronym_live_in_summary_not_abpi(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["abpi"]["identification"]["name"] = "Example Regional Cardiometabolic Biobank"
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_abpi_matches_abpi_model(self):
        from hdr_schemata.models.ABPI import Abpi100

        abpi = json.load(open("../examples/ABPI/1.0.0/example.json"))
        gwdm = Gwdm23(**self.metadata)
        assert gwdm.summary.title.root == abpi["identification"]["name"]
        assert gwdm.summary.shortTitle.root == abpi["identification"]["acronym"]
        assert Abpi100(**abpi).consentAndAccess == gwdm.abpi.consentAndAccess

    def test_missing_values_use_paths_from_the_record_root(self):
        gwdm = Gwdm23(**self.metadata)
        assert {m.field for m in gwdm.missingValues} >= {"abpi.consentAndAccess.other"}

    def test_missing_value_can_name_a_core_field(self):
        metadata = copy.deepcopy(self.metadata)
        del metadata["summary"]["shortTitle"]
        metadata["missingValues"].append({"field": "summary.shortTitle", "reason": "not provided"})
        assert Gwdm23(**metadata)

    def test_missing_value_path_relative_to_abpi_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"].append({"field": "consentAndAccess.other", "reason": "not applicable"})
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_missing_value_for_a_field_with_a_value_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"].append({"field": "summary.title", "reason": "not provided"})
        with pytest.raises(ValidationError):
            Gwdm23(**metadata)

    def test_funders_accepts_abpi_prose(self):
        # ABPI funders are prose, not a comma list; the record relies on
        # summary.funders accepting them as-is.
        metadata = copy.deepcopy(self.metadata)
        metadata["summary"]["funders"] = (
            "Core funding from the Example Research Council (2015-2025, renewed to 2030), "
            "with sample storage supported by Example Heart Charity; "
            "industry partners contribute through access fees."
        )
        assert Gwdm23(**metadata).summary.funders is not None

    def test_example_abstract_follows_the_abpi_template(self):
        # Traser builds summary.abstract from this template; the example is
        # the exemplar sent to ABPI, so it must read exactly as traser writes it.
        # ABPI does not say whether an entry is a cohort or a biobank, so the
        # template names neither on its own.
        assert self.metadata["summary"]["abstract"] == (
            "Example Regional Cardiometabolic Biobank is a cohort or biobank led by Example University "
            "in North West England (~12,000 participants; ~40,000 serum and plasma aliquots). "
            "Therapeutic area: Cardiovascular; metabolic. "
            "Focus: Type 2 diabetes, coronary heart disease and heart failure. "
            "Samples: Serum; plasma; whole blood (DNA)."
        )
