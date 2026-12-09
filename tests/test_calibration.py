"""
Unit Tests for Probability Calibration and ECE Calculation
"""
import pytest
import numpy as np
from sklearn.linear_model import LogisticRegression
from src.models.calibrator import ProbabilityCalibrator


def test_probability_calibrator():
    # Synthetic validation data
    np.random.seed(42)
    X = np.random.randn(100, 4)
    y = (X[:, 0] + X[:, 1] > 0).astype(int)

    base = LogisticRegression()
    base.fit(X[:60], y[:60])

    calibrator = ProbabilityCalibrator(base, method="sigmoid")
    calibrator.fit(X[60:], y[60:])

    probs = calibrator.predict_proba(X[:10])
    assert probs.shape == (10, 2)
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0)
    assert np.allclose(np.sum(probs, axis=1), 1.0)
    assert calibrator.ece_score >= 0.0
