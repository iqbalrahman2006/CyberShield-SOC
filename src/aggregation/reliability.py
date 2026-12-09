"""
Dynamic Multi-Component Reliability Estimation Engine
"""
import numpy as np
from typing import Dict, Any, List


class ReliabilityEstimator:
    """
    Computes dynamic model weights:
    w_i(x) = alpha * Rel_hist(i) + beta * Qual_input(x, i) + gamma * Conf_calib(p_i)
    """

    def __init__(self, alpha: float = 0.50, beta: float = 0.30, gamma: float = 0.20):
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma

    def compute_weights(
        self,
        historical_f1s: List[float],
        eces: List[float],
        calibrated_probs: List[float],
        completeness_ratios: List[float],
        ood_distances: List[float],
        dimensions: List[int]
    ) -> np.ndarray:
        """Calculates normalized reliability weights for a committee of K models."""
        K = len(historical_f1s)
        weights = np.zeros(K)

        for i in range(K):
            # 1. Historical validation fidelity penalized by calibration error
            rel_hist = max(0.01, historical_f1s[i] * (1.0 - min(1.0, eces[i])))
            
            # 2. Input data completeness and OOD Mahalanobis support
            dim = max(1, dimensions[i])
            ood_penalty = np.exp(-0.5 * min(50.0, (ood_distances[i] ** 2) / dim))
            qual_input = completeness_ratios[i] * ood_penalty

            # 3. Calibrated prediction certainty
            p_i = calibrated_probs[i]
            conf_calib = 2.0 * abs(p_i - 0.5)

            # Combined multi-component score
            raw_w = self.alpha * rel_hist + self.beta * qual_input + self.gamma * conf_calib
            weights[i] = max(1e-4, raw_w)

        # Normalize to sum to 1.0
        norm_weights = weights / np.sum(weights)
        return norm_weights
