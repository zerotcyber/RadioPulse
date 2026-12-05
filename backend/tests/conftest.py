import pytest

DEVICE_ID = "0b8c5b5e-1d3e-4a53-9a2e-5f6f1b1e2a10"


@pytest.fixture
def device_id():
    return DEVICE_ID


@pytest.fixture
def good_radio():
    return {
        "status": "ok", "reason": None, "observed_at_ms": 1792249033000,
        "rat": "LTE", "mcc": "621", "mnc": "30", "rsrp": -110, "rsrq": -14,
        "sinr": -1, "level": 1, "ci": 231586631, "pci": 255, "tac": 10665,
        "earfcn": 2852,
    }


@pytest.fixture
def good_netperf():
    return {
        "started_at_ms": 1792249033594, "ended_at_ms": 1792249064727,
        "network_acquired": True,
        "dns": {"attempts": 10, "failures": 0,
                "rtt": {"count": 10, "min_ms": 55.79, "median_ms": 86.78,
                        "p95_ms": 121.12, "max_ms": 121.12}},
        "latency": {"sent": 20, "lost": 0, "jitter_ms": 21.88,
                    "rtt": {"count": 20, "min_ms": 39.72, "median_ms": 58.11,
                            "p95_ms": 114.85, "max_ms": 136.43}},
        "throughput": {"down_mbps": 13.61, "down_ttfb_ms": 423.5,
                       "down_bytes": 3000000, "up_mbps": 4.63,
                       "up_bytes": 1000000},
        "error": None,
    }


@pytest.fixture
def good_measurement(good_radio, good_netperf):
    return {
        "schema_version": 1,
        "measurement_id": "6f1c3f0e-6a52-4a39-9d52-3b1f1a0b7c11",
        "created_at_ms": 1792249064727,
        "sub_id": 2, "carrier": "Airtel NG",
        "radio": good_radio, "netperf": good_netperf,
    }
