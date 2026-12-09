"""
Domain-Specific Feature Engineering and Collinearity Pruning
"""
import pandas as pd
import numpy as np
from typing import List, Tuple


class FeatureEngineer:
    """Computes high-leverage physical cybersecurity ratio features and prunes collinear columns."""

    @staticmethod
    def _extract_series(df: pd.DataFrame, col_names: List[str]) -> np.ndarray:
        """Safely extracts a column as a float numpy array with missing values filled with 0.0."""
        for col in col_names:
            if col in df.columns:
                s = pd.Series(df[col])
                num_s = pd.to_numeric(s, errors="coerce")
                if isinstance(num_s, pd.Series):
                    return num_s.fillna(0.0).to_numpy(dtype=float)
        return np.zeros(len(df), dtype=float)

    @classmethod
    def engineer_netflow_features(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Constructs NetFlow burst and payload ratio features."""
        df_out = df.copy()
        
        # Byte ratio
        fwd_bytes = cls._extract_series(df_out, ["Total Length of Fwd Packets", "sbytes"])
        bwd_bytes = cls._extract_series(df_out, ["Total Length of Bwd Packets", "dbytes"])
        df_out["engineered_byte_ratio"] = (fwd_bytes + 1.0) / (bwd_bytes + 1.0)
        
        # Packet ratio
        fwd_pkts = cls._extract_series(df_out, ["Total Fwd Packets", "spkts"])
        bwd_pkts = cls._extract_series(df_out, ["Total Backward Packets", "dpkts"])
        df_out["engineered_packet_ratio"] = (fwd_pkts + 1.0) / (bwd_pkts + 1.0)
        return df_out

    @staticmethod
    def prune_collinear_features(df: pd.DataFrame, threshold: float = 0.98) -> Tuple[pd.DataFrame, List[str]]:
        """Removes numerical features with pairwise correlation |r| > threshold."""
        num_df = df.select_dtypes(include=[np.number])
        if num_df.empty or num_df.shape[1] < 2:
            return df, []
        
        corr_matrix = num_df.corr().abs()
        upper_tri = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        to_drop = [column for column in upper_tri.columns if any(upper_tri[column] > threshold)]
        
        df_pruned = df.drop(columns=to_drop)
        return df_pruned, to_drop
