"""
CyberShield Multi-Model Bayesian Aggregation Engine
"""
import numpy as np
from typing import List, Dict, Any, Tuple
from src.aggregation.reliability import ReliabilityEstimator
from src.aggregation.conflict import ConflictDetector


class AggregationEngine:
    """Combines calibrated specialist predictions via reliability weighting and assesses conflict."""

    def __init__(self, alpha: float = 0.50, beta: float = 0.30, gamma: float = 0.20, conflict_threshold: float = 0.08):
        self.reliability_estimator = ReliabilityEstimator(alpha=alpha, beta=beta, gamma=gamma)
        self.conflict_detector = ConflictDetector(variance_threshold=conflict_threshold)

    def aggregate(
        self,
        specialist_ids: List[str],
        calibrated_probs: List[float],
        historical_f1s: List[float],
        eces: List[float],
        completeness_ratios: List[float],
        ood_distances: List[float],
        dimensions: List[int]
    ) -> Dict[str, Any]:
        """
        Executes dynamic reliability fusion:
        P* = sum(w_i * p_i) / sum(w_i)
        """
        probs_arr = np.array(calibrated_probs)
        weights = self.reliability_estimator.compute_weights(
            historical_f1s=historical_f1s,
            eces=eces,
            calibrated_probs=calibrated_probs,
            completeness_ratios=completeness_ratios,
            ood_distances=ood_distances,
            dimensions=dimensions
        )

        # Weighted aggregation
        aggregated_p = float(np.sum(weights * probs_arr))

        # Conflict check
        is_conflicted, var_div, shannon_div = self.conflict_detector.evaluate_conflict(
            probabilities=probs_arr,
            weights=weights,
            aggregated_p=aggregated_p
        )

        return {
            "aggregated_probability": aggregated_p,
            "weights": {specialist_ids[i]: float(weights[i]) for i in range(len(specialist_ids))},
            "is_conflicted": is_conflicted,
            "pairwise_variance": var_div,
            "shannon_divergence": shannon_div
        }
