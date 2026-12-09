"""
Unit Tests for CyberShield Pydantic Schemas
"""
import pytest
from src.utils.schema import (
    CyberShieldEventSchema, ThreatAssessment, CommitteeAggregation,
    ModelPrediction, ConflictMetrics, DataQualityDiagnostics,
    ExplainabilityOutput, FeatureContribution, SystemTelemetry,
    ThreatDomain, SeverityTier
)


def test_schema_valid_instantiation():
    """Verifies valid end-to-end event schema instantiation and serialization."""
    event = CyberShieldEventSchema(
        input_domain=ThreatDomain.ENTERPRISE_NETFLOW,
        threat_assessment=ThreatAssessment(
            threat_score=88.4,
            severity_tier=SeverityTier.CRITICAL,
            calibrated_threat_probability=0.884,
            primary_threat_category="DDoS",
            is_anomaly=True
        ),
        committee_aggregation=CommitteeAggregation(
            assigned_committee="NetFlow_Committee",
            models_evaluated=["spec_net_cic17"],
            aggregation_strategy="RELIABILITY_WEIGHTED_FUSION",
            individual_predictions=[
                ModelPrediction(
                    model_id="spec_net_cic17",
                    raw_score=0.92,
                    calibrated_probability=0.884,
                    reliability_weight=1.0,
                    predicted_label="DDoS"
                )
            ],
            conflict_metrics=ConflictMetrics(
                is_conflicted=False,
                pairwise_variance=0.0,
                shannon_divergence=0.0
            )
        ),
        data_quality_diagnostics=DataQualityDiagnostics(
            completeness_ratio=1.0,
            missing_features_count=0,
            mahalanobis_ood_distance=1.2,
            is_out_of_distribution=False
        ),
        explainability=ExplainabilityOutput(
            method="TreeSHAP",
            top_contributing_features=[
                FeatureContribution(feature_name="Flow Packets/s", shap_value=0.35, observed_value=4000.0)
            ],
            natural_language_summary="High packet rate drove the DDoS classification."
        ),
        system_telemetry=SystemTelemetry(
            inference_latency_ms=4.2
        )
    )

    assert event.threat_assessment.threat_score == 88.4
    assert event.threat_assessment.severity_tier == SeverityTier.CRITICAL
    json_data = event.model_dump_json()
    assert "DDoS" in json_data
