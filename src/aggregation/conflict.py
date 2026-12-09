"""
Inter-Model Conflict & Divergence Detector
"""
import numpy as np
from typing import List, Tuple


class ConflictDetector:
    """Computes weighted probability variance and Shannon entropy divergence."""

    def __init__(self, variance_threshold: float = 0.08, entropy_threshold: float = 0.15):
        self.variance_threshold = variance_threshold
        self.entropy_threshold = entropy_threshold

    def evaluate_conflict(self, probabilities: np.ndarray, weights: np.ndarray, aggregated_p: float) -> Tuple[bool, float, float]:
        """
        Calculates:
        1. Weighted pairwise variance: sum(w_i * (p_i - P*)^2) / sum(w_i)
        2. Shannon divergence: H(P*) - sum(w_i * H(p_i))
        """
        if len(probabilities) <= 1:
            return False, 0.0, 0.0

        # 1. Weighted variance
        norm_w = weights / np.sum(weights)
        var_divergence = float(np.sum(norm_w * ((probabilities - aggregated_p) ** 2)))

        # 2. Shannon entropy divergence
        def binary_entropy(p: float) -> float:
            p_clamped = np.clip(p, 1e-6, 1.0 - 1e-6)
            return float(-p_clamped * np.log2(p_clamped) - (1.0 - p_clamped) * np.log2(1.0 - p_clamped))

        h_agg = binary_entropy(aggregated_p)
        h_indiv = np.sum([norm_w[i] * binary_entropy(probabilities[i]) for i in range(len(probabilities))])
        shannon_divergence = float(max(0.0, h_agg - h_indiv))

        is_conflicted = (var_divergence > self.variance_threshold) or (shannon_divergence > self.entropy_threshold)
        return is_conflicted, var_divergence, shannon_divergence
