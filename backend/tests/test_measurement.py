import pytest
from pydantic import ValidationError

from app.schemas import BatchRequest, Measurement


def locs(exc):
    return [e["loc"] for e in exc.value.errors()]


def test_full_measurement_is_accepted(good_measurement):
    Measurement.model_validate(good_measurement)


def test_netperf_only_is_accepted(good_measurement):
    del good_measurement["radio"]
    Measurement.model_validate(good_measurement)


def test_radio_only_is_accepted(good_measurement):
    del good_measurement["netperf"]
    Measurement.model_validate(good_measurement)


def test_needs_at_least_one_block(good_measurement):
    del good_measurement["radio"]
    del good_measurement["netperf"]
    with pytest.raises(ValidationError, match="at least one of radio and netperf"):
        Measurement.model_validate(good_measurement)


def test_unsupported_schema_version_is_rejected(good_measurement):
    good_measurement["schema_version"] = 2
    with pytest.raises(ValidationError) as exc:
        Measurement.model_validate(good_measurement)
    assert locs(exc) == [("schema_version",)]


def test_measurement_id_must_be_a_uuid(good_measurement):
    good_measurement["measurement_id"] = "not-a-uuid"
    with pytest.raises(ValidationError) as exc:
        Measurement.model_validate(good_measurement)
    assert locs(exc) == [("measurement_id",)]


def test_nested_error_reports_its_path(good_measurement):
    good_measurement["radio"]["rsrp"] = 2147483647
    with pytest.raises(ValidationError) as exc:
        Measurement.model_validate(good_measurement)
    assert locs(exc) == [("radio", "rsrp")]


def test_measurement_fields_match_contract():
    assert set(Measurement.model_fields) == {
        "schema_version", "measurement_id", "created_at_ms", "sub_id",
        "carrier", "radio", "netperf"}


def test_batch_must_not_be_empty(device_id):
    with pytest.raises(ValidationError):
        BatchRequest.model_validate({"device_id": device_id, "measurements": []})


def test_batch_size_limit(device_id):
    BatchRequest.model_validate({"device_id": device_id, "measurements": [{}] * 100})
    with pytest.raises(ValidationError):
        BatchRequest.model_validate({"device_id": device_id, "measurements": [{}] * 101})


def test_envelope_does_not_judge_individual_items(device_id):
    BatchRequest.model_validate(
        {"device_id": device_id, "measurements": ["garbage", 5, {}]})
