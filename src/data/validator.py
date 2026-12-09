"""
Data Validation and Quality Assurance for CyberShield Datasets
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple


class DatasetValidator:
    """Validates dataframe integrity, detects leakage risks, and checks schema conformance."""

    @staticmethod
    def inspect_dataframe(df: pd.DataFrame, dataset_name: str) -> Dict[str, Any]:
        """Returns comprehensive diagnostic metrics for a raw dataset."""
        n_rows, n_cols = df.shape
        null_counts = df.isnull().sum().to_dict()
        total_nulls = sum(null_counts.values())
        
        # Check for Infinite values in numerical columns
        num_cols = df.select_dtypes(include=[np.number]).columns
        inf_counts = {}
        for col in num_cols:
            inf_count = int(np.isinf(df[col]).sum())
            if inf_count > 0:
                inf_counts[col] = inf_count

        # Check duplicates
        duplicate_count = int(df.duplicated().sum())

        return {
            "dataset_name": dataset_name,
            "total_instances": n_rows,
            "total_features": n_cols,
            "total_nulls": total_nulls,
            "columns_with_nulls": {k: v for k, v in null_counts.items() if v > 0},
            "infinite_values": inf_counts,
            "duplicate_records": duplicate_count,
            "memory_usage_mb": float(df.memory_usage(deep=True).sum() / (1024 * 1024))
        }

    @staticmethod
    def sanitize_infinite_and_nulls(df: pd.DataFrame) -> pd.DataFrame:
        """Replaces +/- Inf with column max/min and prepares for median imputation."""
        df_clean = df.copy()
        for col in df_clean.select_dtypes(include=[np.number]).columns:
            finite_vals = df_clean[col][np.isfinite(df_clean[col])]
            if len(finite_vals) > 0:
                max_val = finite_vals.max()
                min_val = finite_vals.min()
                df_clean[col] = df_clean[col].replace(np.inf, max_val).replace(-np.inf, min_val)
            else:
                df_clean[col] = df_clean[col].replace([np.inf, -np.inf], 0.0)
        return df_clean
