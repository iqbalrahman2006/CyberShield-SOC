"""
Typed Pydantic Output Schemas for CyberShield
"""
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ConfigDict
import uuid
from datetime import datetime


class ThreatDomain(str, Enum):
    ENTERPRISE_NETFLOW = "ENTERPRISE_NETFLOW"
    IOT_SECURITY = "IOT_SECURITY"
    WEB_PHISHING = "WEB_PHISHING"
    ENDPOINT_MEMORY = "ENDPOINT_MEMORY"


class SeverityTier(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ModelPrediction(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    model_id: str
    raw_score: float
    calibrated_probability: float
    reliability_weight: float
    predicted_label: str


class ConflictMetrics(BaseModel):
    is_conflicted: bool
    pairwise_variance: float
    shannon_divergence: float
    conflict_threshold: float = 0.08


class CommitteeAggregation(BaseModel):
    assigned_committee: str
    models_evaluated: List[str]
    aggregation_strategy: str
    individual_predictions: List[ModelPrediction]
    conflict_metrics: ConflictMetrics


class ThreatAssessment(BaseModel):
    threat_score: float = Field(..., ge=0.0, le=100.0)
    severity_tier: SeverityTier
    calibrated_threat_probability: float = Field(..., ge=0.0, le=1.0)
    primary_threat_category: str
    is_anomaly: bool


class FeatureContribution(BaseModel):
    feature_name: str
    shap_value: float
    observed_value: float


class ExplainabilityOutput(BaseModel):
    method: str
    top_contributing_features: List[FeatureContribution]
    natural_language_summary: str


class DataQualityDiagnostics(BaseModel):
    completeness_ratio: float = Field(..., ge=0.0, le=1.0)
    missing_features_count: int
    mahalanobis_ood_distance: float
    is_out_of_distribution: bool


class SystemTelemetry(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    inference_latency_ms: float
    framework_version: str = "1.0.0-PROD"
    model_versions: Dict[str, str] = Field(default_factory=dict)


class CyberShieldEventSchema(BaseModel):
    model_config = ConfigDict(protected_namespaces=())
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp_utc: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    input_domain: ThreatDomain
    threat_assessment: ThreatAssessment
    committee_aggregation: CommitteeAggregation
    data_quality_diagnostics: DataQualityDiagnostics
    explainability: ExplainabilityOutput
    system_telemetry: SystemTelemetry
