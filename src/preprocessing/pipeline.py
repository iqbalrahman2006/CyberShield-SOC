"""
Strict Leak-Free Preprocessing Pipeline for CyberShield
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import RobustScaler, OneHotEncoder, LabelEncoder
from sklearn.impute import SimpleImputer


class LeakFreePreprocessor(BaseEstimator, TransformerMixin):
    """
    Fits median imputers, RobustScalers, and OneHotEncoders strictly on training partitions.
    Guarantees zero data leakage into validation or test sets.
    """

    def __init__(self, categorical_cols: Optional[List[str]] = None, numerical_cols: Optional[List[str]] = None):
        self.categorical_cols = categorical_cols or []
        self.numerical_cols = numerical_cols or []
        
        self.num_imputer = SimpleImputer(strategy="median")
        self.cat_imputer = SimpleImputer(strategy="constant", fill_value="missing")
        self.scaler = RobustScaler()
        self.encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.label_encoder = LabelEncoder()
        
        self.is_fitted = False
        self.transformed_feature_names: List[str] = []
        self.mean_vector: Optional[np.ndarray] = None
        self.inv_cov_matrix: Optional[np.ndarray] = None
        self.known_classes: set = set()

    def fit(self, X: pd.DataFrame, y: Optional[pd.Series] = None):
        """Fits all transformers strictly on the provided training partition."""
        X_df = X.copy()
        
        # Auto-detect column types if not explicitly provided
        if not self.numerical_cols and not self.categorical_cols:
            self.categorical_cols = list(X_df.select_dtypes(include=["object", "category"]).columns)
            self.numerical_cols = list(X_df.select_dtypes(include=[np.number]).columns)

        # Fit numerical transformers
        if self.numerical_cols:
            X_num = X_df[self.numerical_cols].values
            X_num_imp = self.num_imputer.fit_transform(X_num)
            self.scaler.fit(X_num_imp)

        # Fit categorical transformers
        if self.categorical_cols:
            X_cat = X_df[self.categorical_cols].astype(str).values
            X_cat_imp = self.cat_imputer.fit_transform(X_cat)
            self.encoder.fit(X_cat_imp)

        # Fit target label encoder if y is given
        if y is not None:
            self.label_encoder.fit(y)
            classes = getattr(self.label_encoder, "classes_", None)
            self.known_classes = set(classes) if classes is not None else set()

        # Precompute Mahalanobis distribution centroid and pseudo-inverse covariance for OOD detection
        X_proc = self._transform_features(X_df)
        self.mean_vector = np.mean(X_proc, axis=0)
        cov_matrix = np.cov(X_proc, rowvar=False) + 1e-4 * np.eye(X_proc.shape[1])
        self.inv_cov_matrix = np.linalg.pinv(cov_matrix)

        # Record transformed column names
        names = []
        if self.numerical_cols:
            names.extend(self.numerical_cols)
        if self.categorical_cols and hasattr(self.encoder, "get_feature_names_out"):
            names.extend(list(self.encoder.get_feature_names_out(self.categorical_cols)))
        self.transformed_feature_names = names

        self.is_fitted = True
        return self

    def _transform_features(self, X: pd.DataFrame) -> np.ndarray:
        """Internal transformation helper."""
        X_df = X.copy()
        matrices = []

        if self.numerical_cols:
            missing_num = [c for c in self.numerical_cols if c not in X_df.columns]
            for col in missing_num:
                X_df[col] = np.nan
            X_num = X_df[self.numerical_cols].values
            X_num_imp = self.num_imputer.transform(X_num)
            X_num_scaled = self.scaler.transform(X_num_imp)
            matrices.append(X_num_scaled)

        if self.categorical_cols:
            missing_cat = [c for c in self.categorical_cols if c not in X_df.columns]
            for col in missing_cat:
                X_df[col] = "missing"
            X_cat = X_df[self.categorical_cols].astype(str).values
            X_cat_imp = self.cat_imputer.transform(X_cat)
            X_cat_encoded = self.encoder.transform(X_cat_imp)
            matrices.append(X_cat_encoded)

        if matrices:
            return np.hstack(matrices)
        return np.empty((len(X_df), 0))

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        """Transforms input using fitted training parameters."""
        if not self.is_fitted:
            raise ValueError("LeakFreePreprocessor is not fitted. Call fit() first.")
        return self._transform_features(X)

    def transform_target(self, y: pd.Series) -> np.ndarray:
        """Transforms target labels into standard integer encodings, handling unseen labels."""
        # Replace unseen classes with first known class to prevent crashing
        classes = getattr(self.label_encoder, "classes_", None)
        first_class = classes[0] if classes is not None and len(classes) > 0 else 0
        sanitized_y = [val if val in self.known_classes else first_class for val in y]
        return self.label_encoder.transform(sanitized_y)

    def compute_mahalanobis_distance(self, x_vector: np.ndarray) -> float:
        """Computes out-of-distribution Mahalanobis distance from training centroid."""
        if self.mean_vector is None or self.inv_cov_matrix is None:
            return 0.0
        delta = x_vector.ravel() - self.mean_vector
        d_sq = np.dot(np.dot(delta, self.inv_cov_matrix), delta.T)
        return float(np.sqrt(max(0.0, d_sq)))
