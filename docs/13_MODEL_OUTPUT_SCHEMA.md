# CyberShield: Standardized Model Output Schema

**Document**: `docs/13_MODEL_OUTPUT_SCHEMA.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Unified Typed Prediction Output Contract

[DESIGN DECISION]  
Every specialist model and the top-level CyberShield aggregation pipeline returns a strictly validated JSON / Pydantic schema ensuring end-to-end type safety, observability, and auditability.

```json
{
  "event_id": "a3d7083d-e49c-487e-a7cd-736e5f3682fe",
  "timestamp_utc": "2026-08-31T21:30:00Z",
  "input_domain": "ENTERPRISE_NETFLOW",
  "threat_assessment": {
    "threat_score": 88.4,
    "severity_tier": "CRITICAL",
    "calibrated_threat_probability": 0.884,
    "primary_threat_category": "DDoS",
    "is_anomaly": true
  },
  "committee_aggregation": {
    "assigned_committee": "NetFlow_Security_Committee",
    "models_evaluated": ["spec_net_cic17", "spec_net_unsw15", "spec_net_nslkdd"],
    "aggregation_strategy": "RELIABILITY_WEIGHTED_FUSION",
    "individual_predictions": [
      {
        "model_id": "spec_net_cic17",
        "raw_score": 0.94,
        "calibrated_probability": 0.912,
        "reliability_weight": 0.52,
        "predicted_label": "DDoS"
      },
      {
        "model_id": "spec_net_unsw15",
        "raw_score": 0.88,
        "calibrated_probability": 0.856,
        "reliability_weight": 0.38,
        "predicted_label": "DoS"
      },
      {
        "model_id": "spec_net_nslkdd",
        "raw_score": 0.72,
        "calibrated_probability": 0.710,
        "reliability_weight": 0.10,
        "predicted_label": "neptune"
      }
    ],
    "conflict_metrics": {
      "is_conflicted": false,
      "pairwise_variance": 0.0078,
      "shannon_divergence": 0.0124,
      "conflict_threshold": 0.08
    }
  },
  "data_quality_diagnostics": {
    "completeness_ratio": 1.0,
    "missing_features_count": 0,
    "mahalanobis_ood_distance": 1.42,
    "is_out_of_distribution": false
  },
  "explainability": {
    "method": "TreeSHAP",
    "top_contributing_features": [
      {"feature_name": "Flow Packets/s", "shap_value": 0.382, "observed_value": 45120.0},
      {"feature_name": "SYN Flag Count", "shap_value": 0.245, "observed_value": 1.0},
      {"feature_name": "Flow Duration", "shap_value": -0.091, "observed_value": 120.0}
    ],
    "natural_language_summary": "High packet transmission rate (45,120 pkts/s) and active SYN flags strongly drove the high-confidence DDoS classification."
  },
  "system_telemetry": {
    "inference_latency_ms": 3.84,
    "framework_version": "1.0.0-PROD",
    "model_versions": {
      "spec_net_cic17": "v1.2",
      "spec_net_unsw15": "v1.1",
      "spec_net_nslkdd": "v1.0"
    }
  }
}
```
