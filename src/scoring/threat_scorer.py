"""
Threat Scoring and Operational Prioritization Engine
"""
from typing import Dict, Any
from src.utils.schema import SeverityTier, ThreatAssessment


class ThreatScorer:
    """Computes normalized Threat Score (0-100) and assigns operational severity tiers."""

    def __init__(self, low_th: float = 25.0, med_th: float = 55.0, high_th: float = 85.0):
        self.low_th = low_th
        self.med_th = med_th
        self.high_th = high_th

    def compute_assessment(self, aggregated_prob: float, primary_threat_category: str = "Generic Anomaly") -> ThreatAssessment:
        """Transforms calibrated probability into a structured ThreatAssessment object."""
        clamped_prob = min(1.0, max(0.0, float(aggregated_prob)))
        threat_score = round(clamped_prob * 100.0, 2)

        if threat_score < self.low_th:
            tier = SeverityTier.LOW
            is_anomaly = False
        elif threat_score < self.med_th:
            tier = SeverityTier.MEDIUM
            is_anomaly = True
        elif threat_score < self.high_th:
            tier = SeverityTier.HIGH
            is_anomaly = True
        else:
            tier = SeverityTier.CRITICAL
            is_anomaly = True

        return ThreatAssessment(
            threat_score=threat_score,
            severity_tier=tier,
            calibrated_threat_probability=round(clamped_prob, 4),
            primary_threat_category=primary_threat_category,
            is_anomaly=is_anomaly
        )
