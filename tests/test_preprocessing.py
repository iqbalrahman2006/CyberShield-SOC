"""
Unit Tests for Leak-Free Preprocessing and OOD Calculations
"""
import pytest
import pandas as pd
import numpy as np
from src.preprocessing.pipeline import LeakFreePreprocessor


def test_leak_free_preprocessor():
    # Synthetic train and test data
    X_train = pd.DataFrame({
        "num_1": [10.0, 20.0, 30.0, np.nan, 50.0],
        "cat_1": ["tcp", "udp", "tcp", "icmp", "tcp"]
    })
    y_train = pd.Series(["benign", "attack", "benign", "attack", "benign"])

    X_test = pd.DataFrame({
        "num_1": [15.0, np.nan],
        "cat_1": ["tcp", "unknown_proto"]
    })

    preprocessor = LeakFreePreprocessor()
    preprocessor.fit(X_train, y_train)

    X_train_proc = preprocessor.transform(X_train)
    X_test_proc = preprocessor.transform(X_test)

    assert X_train_proc.shape[0] == 5
    assert X_test_proc.shape[0] == 2
    assert not np.isnan(X_train_proc).any()
    assert not np.isnan(X_test_proc).any()

    # Test OOD Mahalanobis calculation
    ood_dist = preprocessor.compute_mahalanobis_distance(X_test_proc[0])
    assert ood_dist >= 0.0
