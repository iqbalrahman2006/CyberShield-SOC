"""
Post-Hoc Probability Calibration and Verification (Platt Scaling & Isotonic)
"""
import numpy as np
from typing import Dict, Any, Tuple
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import brier_score_loss


class ProbabilityCalibrator:
    """
    Fits and evaluates post-hoc probability calibration on held-out validation sets.
    Computes Expected Calibration Error (ECE) and Brier Score.
    """

    def __init__(self, base_estimator: Any, method: str = "sigmoid"):
        self.base_estimator = base_estimator
        self.method = method
        self.calibrator = CalibratedClassifierCV(estimator=base_estimator, method=method, cv="prefit")
        self.is_fitted = False
        self.ece_score: float = 0.0
        self.brier_score: float = 0.0

    def fit(self, X_val: np.ndarray, y_val: np.ndarray):
        """Fits calibration curve on validation set predictions."""
        self.calibrator.fit(X_val, y_val)
        self.is_fitted = True
        
        # Evaluate calibration quality
        calib_probs = self.calibrator.predict_proba(X_val)
        pos_probs = calib_probs[:, 1] if calib_probs.shape[1] == 2 else np.max(calib_probs, axis=1)
        
        # Brier score
        binary_y = (y_val == 1).astype(int) if len(np.unique(y_val)) == 2 else (y_val > 0).astype(int)
        self.brier_score = float(brier_score_loss(binary_y, pos_probs))
        self.ece_score = self.compute_ece(pos_probs, binary_y)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Returns calibrated probabilities."""
        if not self.is_fitted:
            raise ValueError("ProbabilityCalibrator is not fitted.")
        return self.calibrator.predict_proba(X)

    @staticmethod
    def compute_ece(probs: np.ndarray, y_true: np.ndarray, n_bins: int = 10) -> float:
        """Computes Expected Calibration Error (ECE) across M confidence bins."""
        bin_boundaries = np.linspace(0, 1, n_bins + 1)
        ece = 0.0
        n_samples = len(probs)

        for i in range(n_bins):
            bin_lower = bin_boundaries[i]
            bin_upper = bin_boundaries[i + 1]
            in_bin = (probs >= bin_lower) & (probs < bin_upper if i < n_bins - 1 else probs <= bin_upper)
            prop_in_bin = np.sum(in_bin) / n_samples

            if prop_in_bin > 0:
                accuracy_in_bin = np.mean(y_true[in_bin])
                avg_confidence_in_bin = np.mean(probs[in_bin])
                ece += prop_in_bin * np.abs(accuracy_in_bin - avg_confidence_in_bin)

        return float(ece)
