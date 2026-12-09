"""
Abstract Base Dataset Adapter for CyberShield
"""
from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, List, Optional
from sklearn.model_selection import train_test_split


class BaseDatasetAdapter(ABC):
    """Abstract adapter ensuring uniform, leak-free loading and partitioning across all 8 datasets."""

    def __init__(self, dataset_id: str, name: str, domain: str, target_column: str, drop_columns: Optional[List[str]] = None):
        self.dataset_id = dataset_id
        self.name = name
        self.domain = domain
        self.target_column = target_column
        self.drop_columns = drop_columns or []
        self.feature_names: List[str] = []
        self.class_labels: List[str] = []
        self.raw_data: Optional[pd.DataFrame] = None

    @abstractmethod
    def load_raw(self, path: str) -> pd.DataFrame:
        """Loads raw dataset from disk into a Pandas DataFrame."""
        pass

    def clean_and_prepare(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """Strips whitespace, removes identifier columns, and separates X and y."""
        df_clean = df.copy()
        df_clean.columns = [col.strip() for col in df_clean.columns]
        
        # Drop identifier columns to prevent data leakage
        cols_to_drop = [c for c in self.drop_columns if c in df_clean.columns]
        if cols_to_drop:
            df_clean = df_clean.drop(columns=cols_to_drop)

        # Separate target
        if self.target_column not in df_clean.columns:
            # Try stripped version
            stripped_targets = [c for c in df_clean.columns if c.strip().lower() == self.target_column.lower()]
            if stripped_targets:
                target_col = stripped_targets[0]
            else:
                raise KeyError(f"Target column '{self.target_column}' not found in {self.name} columns: {list(df_clean.columns)[:10]}...")
        else:
            target_col = self.target_column

        y = pd.Series(df_clean[target_col].copy())
        X = pd.DataFrame(df_clean.drop(columns=[target_col]).copy())
        
        self.feature_names = [c for c in X.columns]
        self.class_labels = sorted([str(c) for c in y.unique()])
        return X, y

    def split(self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.20, val_size: float = 0.15, seed: int = 42) -> Dict[str, Any]:
        """
        Performs strict leak-free stratified Train/Validation/Test splitting.
        Safely falls back to random split if any class has fewer than 2 instances.
        """
        min_class_count = y.value_counts().min() if len(y) > 0 else 0
        can_stratify_1 = (min_class_count >= 2) and (len(y.unique()) > 1)

        # First split train+val vs test
        s1 = train_test_split(
            X, y, test_size=test_size, random_state=seed, stratify=y if can_stratify_1 else None
        )
        X_train_val = pd.DataFrame(s1[0])
        X_test = pd.DataFrame(s1[1])
        y_train_val = pd.Series(s1[2])
        y_test = pd.Series(s1[3])
        
        # Second split train vs val
        relative_val_size = val_size / (1.0 - test_size)
        min_class_count_tv = y_train_val.value_counts().min() if len(y_train_val) > 0 else 0
        can_stratify_2 = (min_class_count_tv >= 2) and (len(y_train_val.unique()) > 1)

        s2 = train_test_split(
            X_train_val, y_train_val, test_size=relative_val_size, random_state=seed,
            stratify=y_train_val if can_stratify_2 else None
        )
        X_train = pd.DataFrame(s2[0])
        X_val = pd.DataFrame(s2[1])
        y_train = pd.Series(s2[2])
        y_val = pd.Series(s2[3])

        return {
            "X_train": X_train.reset_index(drop=True),
            "y_train": y_train.reset_index(drop=True),
            "X_val": X_val.reset_index(drop=True),
            "y_val": y_val.reset_index(drop=True),
            "X_test": X_test.reset_index(drop=True),
            "y_test": y_test.reset_index(drop=True),
            "feature_names": list(X.columns),
            "target_name": self.target_column
        }
