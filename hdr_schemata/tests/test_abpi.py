import copy
import json
from pathlib import Path
import pytest
from pydantic import ValidationError

from hdr_schemata.models.ABPI import Abpi100

BASE = Path(__file__).resolve().parent.parent


def get_metadata(model, version):
    return json.loads((BASE / "examples" / model / version / "example.json").read_text())


def get_schema(model, version):
    return json.loads((BASE / "models" / model / version / "schema.json").read_text())


class TestAbpi100:
    metadata = get_metadata("ABPI", "1.0.0")
    json_schema = get_schema("ABPI", "1.0.0")

    def test_validation(self):
        assert Abpi100(**self.metadata) is not None

    def test_json_schema(self):
        schema = Abpi100.model_json_schema()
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

    def test_identification_is_required(self):
        metadata = {k: v for k, v in self.metadata.items() if k != "identification"}
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_name_is_required(self):
        metadata = copy.deepcopy(self.metadata)
        del metadata["identification"]["name"]
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_minimal_record(self):
        metadata = {
            k: self.metadata[k] for k in ("pid", "version", "issued", "modified")
        }
        metadata["identification"] = {"name": "Example Cohort"}
        assert Abpi100(**metadata).fundingAndGovernance is None

    @pytest.mark.parametrize(
        "value",
        [["Public", "Charity", "Private"], ["Private"], ["Uncertain"]],
    )
    def test_funding_source_type_accepted(self, value):
        metadata = copy.deepcopy(self.metadata)
        metadata["fundingAndGovernance"]["fundingSourceType"] = value
        assert Abpi100(**metadata)

    @pytest.mark.parametrize(
        "value",
        [[], ["Public", "Public"], ["Public", "Uncertain"], ["Industry"]],
    )
    def test_funding_source_type_rejected(self, value):
        metadata = copy.deepcopy(self.metadata)
        metadata["fundingAndGovernance"]["fundingSourceType"] = value
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_qualified_answer_rejects_unknown_answer(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["identification"]["ehrLink"]["answer"] = "Maybe"
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_qualified_answer_allows_detail_only(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["identification"]["ehrLink"] = {"detail": "Information not available"}
        assert Abpi100(**metadata).identification.ehrLink.answer is None

    def test_missing_values_are_parsed(self):
        record = Abpi100(**self.metadata)
        reasons = {m.field: m.reason.value for m in record.missingValues}
        assert reasons["diseaseAreaSamplesAndData.other"] == "not provided"
        assert record.diseaseAreaSamplesAndData.other is None

    def test_supplementary_data_is_part_of_clinical_data(self):
        # The survey merged "Supplementary data available" into
        # "Clinical and supplementary data" (2026-12-04); one field holds both.
        metadata = copy.deepcopy(self.metadata)
        metadata["diseaseAreaSamplesAndData"]["supplementaryData"] = "Genotyping"
        with pytest.raises(ValidationError):
            Abpi100(**metadata)
        field = Abpi100.model_json_schema()["$defs"]["DiseaseAreaSamplesAndData"]["properties"]["clinicalDataTypes"]
        assert field["title"] == "Clinical and supplementary data"

    @pytest.mark.parametrize(
        "reason", ["not applicable", "not collected", "not provided", "restricted access"]
    )
    def test_every_missing_value_reason_is_accepted(self, reason):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"][0]["reason"] = reason
        assert Abpi100(**metadata)

    def test_unknown_missing_value_reason_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"][0]["reason"] = "Information not available"
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_missing_value_for_a_field_with_a_value_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"].append({"field": "identification.size", "reason": "not provided"})
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    @pytest.mark.parametrize(
        "field",
        ["identification.previousFunders", "notes.text", "links.url", "Identification.size", "identification..size"],
    )
    def test_missing_value_for_an_unknown_field_is_rejected(self, field):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"].append({"field": field, "reason": "not provided"})
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_duplicate_missing_value_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["missingValues"].append(dict(metadata["missingValues"][0]))
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_missing_value_inside_an_absent_section_is_accepted(self):
        metadata = copy.deepcopy(self.metadata)
        del metadata["consentAndAccess"]
        metadata["missingValues"] = [{"field": "consentAndAccess.other", "reason": "not applicable"}]
        assert Abpi100(**metadata)

    def test_whole_list_field_can_be_missing(self):
        metadata = copy.deepcopy(self.metadata)
        del metadata["links"]
        metadata["missingValues"].append({"field": "links", "reason": "not provided"})
        assert Abpi100(**metadata)

    def test_invalid_contact_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["identification"]["contactPoints"] = ["not-an-email"]
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_link_without_title_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["links"] = [{"url": "https://biobank.example.com/"}]
        with pytest.raises(ValidationError):
            Abpi100(**metadata)

    def test_unknown_property_is_rejected(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["consentAndAccess"]["previousFunders"] = "Example Trust"
        with pytest.raises(ValidationError):
            Abpi100(**metadata)
