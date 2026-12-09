"""
Unit Tests for Reliability Aggregation and Conflict Detection
"""
import pytest
import numpy as np
from src.aggregation.engine import AggregationEngine
from src.aggregation.reliability import ReliabilityEstimator
from src.aggregation.conflict import ConflictDetector


def test_reliability_weight_normalization():
    estimator = ReliabilityEstimator(alpha=0.5, beta=0.3, gamma=0.2)
    weights = estimator.compute_weights(
        historical_f1s=[0.95, 0.85, 0.70],
        eces=[0.02, 0.05, 0.12],
        calibrated_probs=[0.90, 0.85, 0.30],
        completeness_ratios=[1.0, 0.9, 0.8],
        ood_distances=[0.5, 1.2, 3.5],
        dimensions=[10, 10, 10]
    )

    assert len(weights) == 3
    assert np.isclose(np.sum(weights), 1.0)
    assert weights[0] > weights[2]  # Better model & in-distribution should have higher weight


def test_conflict_detector():
    detector = ConflictDetector(variance_threshold=0.08)
    
    # 1. High agreement scenario
    is_conf, var_div, _ = detector.evaluate_conflict(
        probabilities=np.array([0.90, 0.88, 0.92]),
        weights=np.array([0.4, 0.4, 0.2]),
        aggregated_p=0.896
    )
    assert not is_conf
    assert var_div < 0.08

    # 2. Severe conflict scenario
    is_conf_bad, var_div_bad, _ = detector.evaluate_conflict(
        probabilities=np.array([0.95, 0.05]),
        weights=np.array([0.5, 0.5]),
        aggregated_p=0.50
    )
    assert is_conf_bad
    assert var_div_bad > 0.08


def test_aggregation_engine():
    engine = AggregationEngine()
    result = engine.aggregate(
        specialist_ids=["m1", "m2"],
        calibrated_probs=[0.88, 0.84],
        historical_f1s=[0.92, 0.89],
        eces=[0.02, 0.03],
        completeness_ratios=[1.0, 1.0],
        ood_distances=[1.0, 1.1],
        dimensions=[10, 10]
    )

    assert "aggregated_probability" in result
    assert 0.84 <= result["aggregated_probability"] <= 0.88
    assert not result["is_conflicted"]
