import pytest
from pydantic import ValidationError

from app.schemas import DnsMetrics, NetPerf, Radio, Summary

GOOD_DNS = {
    "attempts": 10, "failures": 0,
    "rtt": {"count": 10, "min_ms": 55.79, "median_ms": 86.78,
            "p95_ms": 121.12, "max_ms": 121.12},
}
ALL_NULL_SUMMARY = {"count": 0, "min_ms": None, "median_ms": None,
                    "p95_ms": None, "max_ms": None}
GOOD_RADIO = {
    "status": "ok", "reason": None, "observed_at_ms": 1792249033000,
    "rat": "LTE", "mcc": "621", "mnc": "30", "rsrp": -110, "rsrq": -14,
    "sinr": -1, "level": 1, "ci": 231586631, "pci": 255, "tac": 10665,
    "earfcn": 2852,
}
RADIO_CONTRACT = {"status", "reason", "observed_at_ms", "rat", "mcc", "mnc",
                  "rsrp", "rsrq", "sinr", "level", "ci", "pci", "tac", "earfcn"}


def test_valid_dns_is_accepted():
    DnsMetrics.model_validate(GOOD_DNS)


def test_all_lookups_failed_with_nulls_is_accepted():
    DnsMetrics.model_validate(
        {"attempts": 10, "failures": 10, "rtt": ALL_NULL_SUMMARY})


def test_summary_requires_every_key():
    with pytest.raises(ValidationError) as exc:
        Summary.model_validate({"count": 0})
    assert exc.value.error_count() == 4


def test_dns_failures_cannot_exceed_attempts():
    with pytest.raises(ValidationError, match="failures cannot exceed attempts"):
        DnsMetrics.model_validate({**GOOD_DNS, "failures": 11})


def test_valid_radio_is_accepted():
    Radio.model_validate(GOOD_RADIO)


def test_radio_fields_match_contract():
    assert set(Radio.model_fields) == RADIO_CONTRACT


def test_radio_unavailable_forbids_values():
    data = {**GOOD_RADIO, "status": "unavailable", "reason": "no_service"}
    with pytest.raises(ValidationError, match="no radio values allowed"):
        Radio.model_validate(data)


def test_radio_rejects_android_sentinel():
    with pytest.raises(ValidationError) as exc:
        Radio.model_validate({**GOOD_RADIO, "rsrp": 2147483647})
    found = [(e["loc"], e["type"]) for e in exc.value.errors()]
    assert found == [(("rsrp",), "less_than_equal")]


def test_unacquired_netperf_is_accepted():
    NetPerf.model_validate({
        "started_at_ms": 1792249033579, "ended_at_ms": 1792249033600,
        "network_acquired": False, "dns": None, "latency": None,
        "throughput": None, "error": "no cellular Network available for this subId",
    })
