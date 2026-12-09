"""
Base Specialist Model Class
"""
from abc import ABC, abstractmethod
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional
from src.preprocessing.pipeline import LeakFreePreprocessor
from src.models.calibrator import ProbabilityCalibrator


class BaseSpecialistModel(ABC):
    """Abstract wrapper encapsulating preprocessing, base estimator, calibrator, and metadata."""

    def __init__(self, model_id: str, dataset_id: str, domain: str, base_estimator: Any, preprocessor: LeakFreePreprocessor):
        self.model_id = model_id
        self.dataset_id = dataset_id
        self.domain = domain
        self.base_estimator = base_estimator
        self.preprocessor = preprocessor
        self.calibrator: Optional[ProbabilityCalibrator] = None
        self.historical_f1: float = 0.85
        self.is_trained: bool = False

    def fit(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series):
        """Fits preprocessor, estimator, and validation probability calibrator."""
        # Fit preprocessor on training data
        self.preprocessor.fit(X_train, y_train)
        X_train_proc = self.preprocessor.transform(X_train)
        y_train_enc = self.preprocessor.transform_target(y_train)
        
        # Fit base estimator
        self.base_estimator.fit(X_train_proc, y_train_enc)

        # Fit calibrator on validation partition
        X_val_proc = self.preprocessor.transform(X_val)
        y_val_enc = self.preprocessor.transform_target(y_val)
        self.calibrator = ProbabilityCalibrator(self.base_estimator, method="sigmoid")
        self.calibrator.fit(X_val_proc, y_val_enc)

        self.is_trained = True
        return self

    def predict_calibrated(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Returns predicted class and calibrated probabilities."""
        if not self.is_trained or self.calibrator is None:
            raise ValueError(f"Specialist {self.model_id} is not trained.")
        X_proc = self.preprocessor.transform(X)
        probs = self.calibrator.predict_proba(X_proc)
        preds = np.argmax(probs, axis=1)
        return preds, probs
