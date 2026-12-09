"""
Unified End-to-End CyberShield Inference Pipeline
"""
import os
import time
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from src.routing.router import InputRouter
from src.aggregation.engine import AggregationEngine
from src.scoring.threat_scorer import ThreatScorer
from src.explainability.explainer import ModelExplainer
from src.utils.schema import (
    CyberShieldEventSchema, ThreatAssessment, CommitteeAggregation,
    ModelPrediction, ConflictMetrics, DataQualityDiagnostics,
    ExplainabilityOutput, SystemTelemetry, ThreatDomain
)


class CyberShieldInferencePipeline:
    """End-to-end inference coordinator orchestrating routing, calibration, reliability aggregation, scoring, and XAI."""

    def __init__(self, specialists: Optional[Dict[str, Any]] = None, models_dir: str = "models"):
        self.specialists = specialists or {}
        self.router = InputRouter()
        self.aggregator = AggregationEngine()
        self.scorer = ThreatScorer()
        self.models_dir = models_dir

        # Auto-load trained models from disk if not explicitly passed
        if not self.specialists and os.path.exists(models_dir):
            for model_id in os.listdir(models_dir):
                joblib_path = os.path.join(models_dir, model_id, "specialist.joblib")
                if os.path.exists(joblib_path):
                    try:
                        self.specialists[model_id] = joblib.load(joblib_path)
                    except Exception:
                        pass

    def register_specialist(self, model_id: str, model_instance: Any):
        """Registers a trained BaseSpecialistModel instance."""
        self.specialists[model_id] = model_instance

    def process_event(self, raw_record: Dict[str, Any]) -> CyberShieldEventSchema:
        """Executes full inference lifecycle on a raw telemetry dictionary."""
        start_time = time.perf_counter()

        # 1. Routing & Domain Classification
        domain = self.router.classify_domain(raw_record)
        committee_model_ids = self.router.get_committee_for_domain(domain)
        df_single = pd.DataFrame([raw_record])

        # 2. Specialist Committee Inference & Calibration
        individual_preds: List[ModelPrediction] = []
        calibrated_probs: List[float] = []
        hist_f1s: List[float] = []
        eces: List[float] = []
        completeness_ratios: List[float] = []
        ood_distances: List[float] = []
        dimensions: List[int] = []
        
        primary_specialist_id = committee_model_ids[0] if committee_model_ids else "none"
        primary_model = None

        for model_id in committee_model_ids:
            if model_id in self.specialists:
                spec = self.specialists[model_id]
                preds, probs = spec.predict_calibrated(df_single)
                pos_prob = float(probs[0, 1] if probs.shape[1] == 2 else np.max(probs[0]))
                
                # Diagnostics
                x_proc = spec.preprocessor.transform(df_single)[0]
                ood_dist = spec.preprocessor.compute_mahalanobis_distance(x_proc)
                completeness = 1.0 - (sum(pd.isna(df_single.iloc[0])) / max(1, len(df_single.columns)))

                calibrated_probs.append(pos_prob)
                hist_f1s.append(getattr(spec, "historical_f1", 0.88))
                eces.append(getattr(spec.calibrator, "ece_score", 0.03))
                completeness_ratios.append(completeness)
                ood_distances.append(ood_dist)
                dimensions.append(len(x_proc))

                pred_label = "Attack" if pos_prob > 0.5 else "Benign"
                individual_preds.append(
                    ModelPrediction(
                        model_id=model_id,
                        raw_score=round(pos_prob, 4),
                        calibrated_probability=round(pos_prob, 4),
                        reliability_weight=0.0,  # Updated after aggregation
                        predicted_label=pred_label
                    )
                )
                if model_id == primary_specialist_id:
                    primary_model = spec
            else:
                # Fallback mock for un-instantiated baseline
                calibrated_probs.append(0.50)
                hist_f1s.append(0.80)
                eces.append(0.05)
                completeness_ratios.append(1.0)
                ood_distances.append(1.0)
                dimensions.append(10)
                individual_preds.append(
                    ModelPrediction(
                        model_id=model_id,
                        raw_score=0.50,
                        calibrated_probability=0.50,
                        reliability_weight=0.0,
                        predicted_label="Unknown"
                    )
                )

        # 3. Dynamic Reliability Aggregation
        agg_result = self.aggregator.aggregate(
            specialist_ids=committee_model_ids,
            calibrated_probs=calibrated_probs,
            historical_f1s=hist_f1s,
            eces=eces,
            completeness_ratios=completeness_ratios,
            ood_distances=ood_distances,
            dimensions=dimensions
        )

        # Update weights in output
        for p in individual_preds:
            p.reliability_weight = round(agg_result["weights"].get(p.model_id, 0.0), 4)

        # 4. Threat Scoring
        threat_assessment = self.scorer.compute_assessment(
            aggregated_prob=agg_result["aggregated_probability"],
            primary_threat_category="DDoS / Suspicious Flood" if agg_result["aggregated_probability"] > 0.5 else "Benign Traffic"
        )

        # 5. Explainability Attribution
        if primary_model is not None:
            explainer = ModelExplainer(primary_model.base_estimator, primary_model.preprocessor.transformed_feature_names)
            x_proc_primary = primary_model.preprocessor.transform(df_single)[0]
            xai_output = explainer.explain_instance(
                x_proc=x_proc_primary,
                x_raw=raw_record,
                predicted_label=threat_assessment.primary_threat_category
            )
        else:
            xai_output = ExplainabilityOutput(
                method="BaselineHeuristic",
                top_contributing_features=[],
                natural_language_summary="Baseline heuristic rule matching."
            )

        latency_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

        return CyberShieldEventSchema(
            input_domain=domain,
            threat_assessment=threat_assessment,
            committee_aggregation=CommitteeAggregation(
                assigned_committee=f"{domain.value}_Committee",
                models_evaluated=committee_model_ids,
                aggregation_strategy="RELIABILITY_WEIGHTED_FUSION",
                individual_predictions=individual_preds,
                conflict_metrics=ConflictMetrics(
                    is_conflicted=agg_result["is_conflicted"],
                    pairwise_variance=round(agg_result["pairwise_variance"], 4),
                    shannon_divergence=round(agg_result["shannon_divergence"], 4)
                )
            ),
            data_quality_diagnostics=DataQualityDiagnostics(
                completeness_ratio=round(float(np.mean(completeness_ratios)), 4),
                missing_features_count=int(sum(pd.isna(df_single.iloc[0]))),
                mahalanobis_ood_distance=round(float(np.mean(ood_distances)), 4),
                is_out_of_distribution=bool(np.mean(ood_distances) > 4.0)
            ),
            explainability=xai_output,
            system_telemetry=SystemTelemetry(
                inference_latency_ms=latency_ms,
                framework_version="1.0.0-PROD",
                model_versions={m: "1.0.0" for m in committee_model_ids}
            )
        )
