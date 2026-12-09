"""
Input Router and Modality Classifier
"""
import pandas as pd
from typing import Dict, Any, Tuple, List
from src.utils.schema import ThreatDomain


class IncompatibleSchemaError(Exception):
    """Raised when an input record cannot be mapped to any known domain schema."""
    pass


class InputRouter:
    """Inspects telemetry feature keys and routes inputs to appropriate Domain Committees."""

    DOMAIN_KEYWORD_MAP = {
        ThreatDomain.ENTERPRISE_NETFLOW: ["flow", "fwd", "bwd", "duration", "syn", "iat", "spkts", "dpkts", "sbytes"],
        ThreatDomain.IOT_SECURITY: ["seq", "drate", "srate", "n_in_conn", "state_number", "conn_state"],
        ThreatDomain.WEB_PHISHING: ["url", "entropy", "domain", "anchor", "ssl", "tld", "shortining_service"],
        ThreatDomain.ENDPOINT_MEMORY: ["pslist", "malfind", "ldrmodules", "handles", "dlllist", "svcscan", "callbacks"]
    }

    COMMITTEE_SPECIALIST_MAP = {
        ThreatDomain.ENTERPRISE_NETFLOW: ["spec_net_cic17", "spec_net_unsw15", "spec_net_nslkdd"],
        ThreatDomain.IOT_SECURITY: ["spec_iot_bot", "spec_iot_ton"],
        ThreatDomain.WEB_PHISHING: ["spec_web_url", "spec_web_phish"],
        ThreatDomain.ENDPOINT_MEMORY: ["spec_mem_mal"]
    }

    @classmethod
    def classify_domain(cls, record: Dict[str, Any]) -> ThreatDomain:
        """Determines target domain based on feature key overlap scores."""
        keys_lower = [k.lower() for k in record.keys()]
        domain_scores = {}

        for domain, keywords in cls.DOMAIN_KEYWORD_MAP.items():
            score = 0
            for kw in keywords:
                if any(kw in k for k in keys_lower):
                    score += 1
            domain_scores[domain] = score

        best_domain = max(domain_scores, key=lambda d: domain_scores[d])
        if domain_scores[best_domain] == 0:
            raise IncompatibleSchemaError(f"Input feature keys do not match any known domain signatures: {list(record.keys())[:5]}")
        return best_domain

    @classmethod
    def get_committee_for_domain(cls, domain: ThreatDomain) -> List[str]:
        """Returns the list of specialist model IDs assigned to the domain committee."""
        return cls.COMMITTEE_SPECIALIST_MAP.get(domain, [])
