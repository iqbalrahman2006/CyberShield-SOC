"""
Unit Tests for CyberShield Input Routing Engine
"""
import pytest
from src.routing.router import InputRouter, IncompatibleSchemaError
from src.utils.schema import ThreatDomain


def test_classify_netflow_domain():
    sample = {
        "Flow Duration": 120,
        "Total Fwd Packets": 100,
        "Total Backward Packets": 80,
        "Flow Packets/s": 1500.0,
        "SYN Flag Count": 1
    }
    domain = InputRouter.classify_domain(sample)
    assert domain == ThreatDomain.ENTERPRISE_NETFLOW
    committee = InputRouter.get_committee_for_domain(domain)
    assert "spec_net_cic17" in committee


def test_classify_iot_domain():
    sample = {
        "seq": 1024,
        "stddev": 0.05,
        "drate": 25000.0,
        "srate": 50000.0,
        "N_IN_Conn_P_SrcIP": 200
    }
    domain = InputRouter.classify_domain(sample)
    assert domain == ThreatDomain.IOT_SECURITY
    committee = InputRouter.get_committee_for_domain(domain)
    assert "spec_iot_bot" in committee


def test_classify_web_domain():
    sample = {
        "url_length": 65,
        "domain_length": 22,
        "entropy": 4.15,
        "has_ip_address": 0
    }
    domain = InputRouter.classify_domain(sample)
    assert domain == ThreatDomain.WEB_PHISHING


def test_classify_memory_domain():
    sample = {
        "pslist.nproc": 45,
        "malfind.ninjections": 5,
        "ldrmodules.not_in_load": 12
    }
    domain = InputRouter.classify_domain(sample)
    assert domain == ThreatDomain.ENDPOINT_MEMORY


def test_incompatible_schema_error():
    malformed = {"completely_unrelated_key_1": 123, "unrelated_key_2": "abc"}
    with pytest.raises(IncompatibleSchemaError):
        InputRouter.classify_domain(malformed)
