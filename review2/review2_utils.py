"""
review2_utils.py
Core analytical and computational engine for PBL-II Project Review-2
CyberShield SOC: Enterprise Defensive AI Operations

Implements:
  1. Safe environment and scikit-learn compatibility hooks.
  2. Dataset ingestion, sanitization, and dimension extraction for CIC-IDS2017.
  3. Unsupervised K-Means clustering engine with PCA 2D projection, centroids,
     elbow inertia curve, and comprehensive evaluation metrics (Silhouette, Davies-Bouldin, Calinski-Harabasz).
  4. Mathematically exact Hidden Markov Model (HMM) engine with discrete emissions,
     empirical and Baum-Welch (EM) estimation, forward sequence likelihood,
     and Viterbi hidden state trajectory decoding.
  5. Multi-model supervised classification comparison (Logistic Regression, Random Forest,
     Extra Trees, Decision Tree) with confusion matrices and latency benchmarks.
  6. High-aesthetic visualization helpers consistent with CyberShield dark theme.

Zero hardcoded results; all metrics are computed from real CyberShield telemetry.
"""

import os
import sys
import time
import types
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional

# Ensure scikit-learn ensemble can load even under strict Application Control policies
if "sklearn.ensemble._hist_gradient_boosting.gradient_boosting" not in sys.modules:
    try:
        from sklearn.ensemble import RandomForestClassifier
    except Exception:
        m = types.ModuleType("sklearn.ensemble._hist_gradient_boosting.gradient_boosting")
        m.HistGradientBoostingClassifier = object
        m.HistGradientBoostingRegressor = object
        sys.modules["sklearn.ensemble._hist_gradient_boosting"] = types.ModuleType("sklearn.ensemble._hist_gradient_boosting")
        sys.modules["sklearn.ensemble._hist_gradient_boosting.gradient_boosting"] = m

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    silhouette_score, davies_bouldin_score, calinski_harabasz_score,
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, adjusted_rand_score,
    normalized_mutual_info_score
)
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier

from src.data.adapters import CICIDS2017Adapter
from src.data.validator import DatasetValidator


# =============================================================================
# 1. DATASET INGESTION & EXPLORATION UTILITIES
# =============================================================================

DEFAULT_DATASET_PATH = "data/raw/cic_ids2017/cic_ids2017_sample.csv"

def load_cybershield_dataset(path: str = DEFAULT_DATASET_PATH) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Loads raw and sanitized versions of the CyberShield CIC-IDS2017 network traffic dataset.
    Returns:
        (raw_df, cleaned_df)
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset path does not exist: {path}")

    raw_df = pd.read_csv(path, encoding="latin-1", low_memory=False)
    cleaned_df = DatasetValidator.sanitize_infinite_and_nulls(raw_df.copy())
    cleaned_df.columns = [c.strip() for c in cleaned_df.columns]
    raw_df.columns = [c.strip() for c in raw_df.columns]
    return raw_df, cleaned_df


def get_dataset_metadata(raw_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Dynamically extracts all required dataset metadata, dimensions, and feature properties.
    """
    num_rows, num_cols = cleaned_df.shape
    target_col = "Label" if "Label" in cleaned_df.columns else cleaned_df.columns[-1]

    # Meta columns dropped during model training
    meta_cols = ["Source IP", "Destination IP", "Timestamp", "Flow ID", "External IP"]
    meta_in_data = [c for c in meta_cols if c in cleaned_df.columns]

    # Column type categorization
    num_cols_list = list(cleaned_df.select_dtypes(include=[np.number]).columns)
    cat_cols_list = [c for c in cleaned_df.columns if c not in num_cols_list and c != target_col]

    # Feature columns used for ML (numerical features excluding identifiers and target)
    ml_features = [c for c in num_cols_list if c not in meta_in_data and c != target_col]

    # Missing values and duplicates
    total_raw_nulls = int(raw_df.isnull().sum().sum())
    total_cleaned_nulls = int(cleaned_df.isnull().sum().sum())
    duplicate_rows = int(raw_df.duplicated().sum())

    # Target class distribution
    target_counts = cleaned_df[target_col].value_counts().to_dict()
    target_pcts = {k: round(v / num_rows * 100, 2) for k, v in target_counts.items()}
    benign_count = target_counts.get("BENIGN", 0)
    malicious_count = num_rows - benign_count
    imbalance_ratio = round(max(target_counts.values()) / max(min(target_counts.values()), 1), 2)

    # Feature descriptions dictionary
    feature_catalog = {}
    for col in cleaned_df.columns:
        dtype = str(cleaned_df[col].dtype)
        sample = str(cleaned_df[col].iloc[0]) if len(cleaned_df) > 0 else "N/A"
        if col == target_col:
            desc = "Ground truth attack classification label (Target Variable: BENIGN vs Attack)"
            role = "Target Label"
        elif col in meta_cols:
            desc = f"Network flow identifier/metadata ({col}); dropped to prevent data leakage"
            role = "Metadata (Dropped)"
        elif "Duration" in col or "IAT" in col:
            desc = "Temporal timing metric capturing flow lifetime or packet inter-arrival latency"
            role = "ML Feature (Temporal)"
        elif "Packet" in col:
            desc = "Volumetric packet transmission count across forward/backward directions"
            role = "ML Feature (Volumetric)"
        elif "Length" in col or "Byte" in col:
            desc = "Payload size volume in bytes or transfer transmission rate"
            role = "ML Feature (Payload/Rate)"
        elif "Flag" in col:
            desc = "TCP control header flag count (e.g. SYN, ACK) signaling connection state"
            role = "ML Feature (Protocol Behavior)"
        else:
            desc = "Aggregated statistical network telemetry attribute"
            role = "ML Feature"

        feature_catalog[col] = {
            "dtype": dtype,
            "sample_value": sample,
            "description": desc,
            "role": role,
            "is_numerical": col in num_cols_list
        }

    return {
        "problem_statement": "CyberShield SOC: Enterprise Multi-Vector Threat Triage & Network Intrusion Detection",
        "dataset_name": "CIC-IDS2017 (Canadian Institute for Cybersecurity)",
        "provenance": "Generated by UNB / CSE on emulated production network testbeds capturing real benign profiles and live attack payloads.",
        "total_rows": num_rows,
        "total_cols": num_cols,
        "target_column": target_col,
        "target_classes": sorted(list(target_counts.keys())),
        "class_counts": target_counts,
        "class_percentages": target_pcts,
        "benign_count": benign_count,
        "benign_pct": round(benign_count / num_rows * 100, 2),
        "malicious_count": malicious_count,
        "malicious_pct": round(malicious_count / num_rows * 100, 2),
        "imbalance_ratio": imbalance_ratio,
        "numerical_features_count": len(num_cols_list),
        "numerical_features": num_cols_list,
        "categorical_features_count": len(cat_cols_list),
        "categorical_features": cat_cols_list,
        "metadata_columns": meta_in_data,
        "ml_features": ml_features,
        "raw_nulls": total_raw_nulls,
        "cleaned_nulls": total_cleaned_nulls,
        "duplicate_rows": duplicate_rows,
        "feature_catalog": feature_catalog
    }


# =============================================================================
# 2. CLUSTERING ALGORITHM IMPLEMENTATION (K-MEANS)
# =============================================================================

def run_kmeans_clustering(
    df: pd.DataFrame,
    features: List[str],
    n_clusters: int = 3,
    scaler_type: str = "RobustScaler",
    random_state: int = 42
) -> Dict[str, Any]:
    """
    Executes K-Means clustering on specified CyberShield network traffic features.
    Computes cluster assignments, centroids, 2D PCA projection, and rigorous unsupervised metrics.
    """
    X = df[features].copy().astype(float).values
    
    # Feature scaling
    if scaler_type == "RobustScaler":
        scaler = RobustScaler()
    else:
        scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Fit K-Means
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10, max_iter=300)
    cluster_labels = kmeans.fit_predict(X_scaled)
    inertia = float(kmeans.inertia_)

    # Unsupervised Evaluation Metrics
    # Note: Silhouette and Calinski-Harabasz require at least 2 distinct clusters
    if len(np.unique(cluster_labels)) > 1:
        silhouette = float(silhouette_score(X_scaled, cluster_labels))
        davies_bouldin = float(davies_bouldin_score(X_scaled, cluster_labels))
        calinski_harabasz = float(calinski_harabasz_score(X_scaled, cluster_labels))
    else:
        silhouette = 0.0
        davies_bouldin = 0.0
        calinski_harabasz = 0.0

    # Cluster sizes and percentage breakdown
    unique_clusters, counts = np.unique(cluster_labels, return_counts=True)
    cluster_sizes = {int(k): int(v) for k, v in zip(unique_clusters, counts)}
    cluster_percentages = {int(k): round(v / len(df) * 100, 2) for k, v in cluster_sizes.items()}

    # PCA 2D Dimensionality Reduction for Visualization
    pca = PCA(n_components=2, random_state=random_state)
    pca_coords = pca.fit_transform(X_scaled)
    pca_centroids = pca.transform(kmeans.cluster_centers_)
    explained_var = [round(float(v) * 100, 2) for v in pca.explained_variance_ratio_]

    # Centroid profiles in original feature space
    centroids_orig = scaler.inverse_transform(kmeans.cluster_centers_)
    centroids_df = pd.DataFrame(centroids_orig, columns=features)
    centroids_df.index = [f"Cluster {i}" for i in range(n_clusters)]

    # Ground-truth alignment if Label is available
    alignment_summary = {}
    target_col = "Label" if "Label" in df.columns else None
    if target_col is not None:
        y_true = df[target_col].astype(str).values
        contingency = pd.crosstab(
            pd.Series(cluster_labels, name="Cluster"),
            pd.Series(y_true, name="Ground Truth"),
            margins=True
        )
        ari = float(adjusted_rand_score(y_true, cluster_labels))
        nmi = float(normalized_mutual_info_score(y_true, cluster_labels))

        # Calculate cluster purity
        # Purity = sum(max_class_in_cluster) / N
        max_overlap_sum = 0
        cluster_dominant_labels = {}
        for c in range(n_clusters):
            mask = (cluster_labels == c)
            if np.sum(mask) > 0:
                labels_in_c = y_true[mask]
                vals, freqs = np.unique(labels_in_c, return_counts=True)
                dominant_idx = np.argmax(freqs)
                dominant_label = vals[dominant_idx]
                dominant_count = freqs[dominant_idx]
                max_overlap_sum += dominant_count
                cluster_dominant_labels[c] = {
                    "dominant_label": dominant_label,
                    "dominant_count": int(dominant_count),
                    "cluster_total": int(np.sum(mask)),
                    "purity_pct": round(dominant_count / np.sum(mask) * 100, 2)
                }
        purity = round(max_overlap_sum / len(df), 4)

        alignment_summary = {
            "contingency_matrix": contingency,
            "adjusted_rand_index": round(ari, 4),
            "normalized_mutual_info": round(nmi, 4),
            "cluster_purity": purity,
            "cluster_dominant_labels": cluster_dominant_labels
        }

    return {
        "n_clusters": n_clusters,
        "features": features,
        "scaler_type": scaler_type,
        "cluster_labels": cluster_labels,
        "cluster_sizes": cluster_sizes,
        "cluster_percentages": cluster_percentages,
        "inertia": round(inertia, 2),
        "silhouette_score": round(silhouette, 4),
        "davies_bouldin_index": round(davies_bouldin, 4),
        "calinski_harabasz_score": round(calinski_harabasz, 2),
        "pca_coords": pca_coords,
        "pca_centroids": pca_centroids,
        "pca_explained_variance": explained_var,
        "centroids_original_space": centroids_df,
        "alignment_summary": alignment_summary
    }


def compute_kmeans_elbow_curve(
    df: pd.DataFrame,
    features: List[str],
    k_range: range = range(2, 9),
    scaler_type: str = "RobustScaler",
    random_state: int = 42
) -> pd.DataFrame:
    """
    Computes Inertia and Silhouette scores across multiple k values for Elbow Analysis.
    """
    X = df[features].copy().astype(float).values
    scaler = RobustScaler() if scaler_type == "RobustScaler" else StandardScaler()
    X_scaled = scaler.fit_transform(X)

    records = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=random_state, n_init=10, max_iter=200)
        labels = km.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, labels))
        db = float(davies_bouldin_score(X_scaled, labels))
        ch = float(calinski_harabasz_score(X_scaled, labels))
        records.append({
            "k": k,
            "Inertia": round(float(km.inertia_), 2),
            "Silhouette Score": round(sil, 4),
            "Davies-Bouldin Index": round(db, 4),
            "Calinski-Harabasz": round(ch, 2)
        })
    return pd.DataFrame(records)


# =============================================================================
# 3. HIDDEN MARKOV MODEL (HMM) ENGINE FOR SEQUENTIAL TRAFFIC ANALYSIS
# =============================================================================

class CyberShieldHMM:
    """
    Pure NumPy/SciPy Discrete Hidden Markov Model engineered for CyberShield SOC.
    Features:
      - N Hidden Operational States:
          0: Benign Nominal (Normal Enterprise Background)
          1: Suspicious Reconnaissance (Stealth Probing / Port Scanning)
          2: Volumetric Cyber Attack (DDoS Flood / DoS Resource Saturation)
      - M Discrete Observable Events:
          0: Low-Rate Benign Flow (nominal byte/packet rates, standard ACK handshake)
          1: SYN Surge / Flag Anomaly (high SYN flags, incomplete handshakes)
          2: High-Rate Volumetric Flood (extreme packets/s or bytes/s)
          3: Fast Inter-Arrival Burst (very low Flow IAT Mean, rapid sequential bursts)
      - Forward Algorithm for exact sequence log-likelihood computation.
      - Viterbi Algorithm for dynamic programming hidden state trajectory decoding.
      - Supervised frequency estimation and Baum-Welch (EM) parameter estimation.
    """

    STATE_NAMES = [
        "State 0: Benign Nominal",
        "State 1: Suspicious Reconnaissance",
        "State 2: Volumetric Cyber Attack"
    ]

    OBSERVATION_NAMES = [
        "Obs 0: Low-Rate Benign Flow",
        "Obs 1: SYN Surge / Flag Anomaly",
        "Obs 2: High-Rate Volumetric Flood",
        "Obs 3: Fast Inter-Arrival Burst"
    ]

    def __init__(self, n_states: int = 3, n_observations: int = 4):
        self.n_states = n_states
        self.n_observations = n_observations

        # Model parameters lambda = (A, B, pi)
        self.pi = np.full(n_states, 1.0 / n_states)          # Initial probabilities (N,)
        self.A = np.full((n_states, n_states), 1.0 / n_states) # State transition matrix (N x N)
        self.B = np.full((n_states, n_observations), 1.0 / n_observations) # Emission matrix (N x M)
        self.is_fitted = False

    @staticmethod
    def discretize_flow_record(row: pd.Series) -> int:
        """
        Maps a continuous CyberShield network flow record into one of 4 discrete observable events.
        Based on domain-grounded feature thresholds from CIC-IDS2017:
          - SYN Flag Count & ACK Flag Count
          - Flow Packets/s & Flow Bytes/s
          - Flow IAT Mean & Total Packets
        """
        syn_count = float(row.get("SYN Flag Count", 0))
        ack_count = float(row.get("ACK Flag Count", 0))
        pkt_rate = float(row.get("Flow Packets/s", 0))
        byte_rate = float(row.get("Flow Bytes/s", 0))
        iat_mean = float(row.get("Flow IAT Mean", 1.0))
        fwd_pkts = float(row.get("Total Fwd Packets", 1))

        # Rule 1: High SYN flags with low/zero ACK indicates SYN Flood or Port Scan probing
        if syn_count > 50 or (syn_count > 0 and ack_count == 0):
            return 1  # Obs 1: SYN Surge / Flag Anomaly

        # Rule 2: Extreme packets/s or bytes/s indicates volumetric DDoS/DoS flood
        if pkt_rate > 500.0 or byte_rate > 50000.0:
            return 2  # Obs 2: High-Rate Volumetric Flood

        # Rule 3: Fast inter-arrival bursts with elevated forward packets
        if iat_mean < 0.05 and fwd_pkts > 15:
            return 3  # Obs 3: Fast Inter-Arrival Burst

        # Default: Low-rate nominal flow
        return 0  # Obs 0: Low-Rate Benign Flow

    @classmethod
    def discretize_dataset(cls, df: pd.DataFrame) -> np.ndarray:
        """Discretizes an entire dataframe of network flow records into integer observation symbols."""
        return np.array([cls.discretize_flow_record(df.iloc[i]) for i in range(len(df))], dtype=int)

    def fit_supervised_empirical(
        self,
        observations: np.ndarray,
        ground_truth_labels: np.ndarray,
        laplace_smoothing: float = 1.0
    ) -> "CyberShieldHMM":
        """
        Estimates HMM parameters lambda=(A, B, pi) using empirical transition and emission frequencies
        from CyberShield's ground truth operational attack mapping:
          - BENIGN -> State 0 (Benign Nominal)
          - PortScan -> State 1 (Suspicious Reconnaissance)
          - DDoS / DoS Hulk -> State 2 (Volumetric Cyber Attack)
        Applies Laplace smoothing (+1) to guarantee ergodicity and numerical stability.
        """
        # Map labels to 3 hidden states
        state_map = {
            "BENIGN": 0,
            "PortScan": 1,
            "DDoS": 2,
            "DoS Hulk": 2
        }
        states = np.array([state_map.get(str(lbl).strip(), 0) for lbl in ground_truth_labels], dtype=int)
        T = len(observations)

        # 1. Initial State Distribution pi
        pi_counts = np.zeros(self.n_states) + laplace_smoothing
        pi_counts[states[0]] += 1.0
        self.pi = pi_counts / np.sum(pi_counts)

        # 2. Transition Matrix A
        A_counts = np.zeros((self.n_states, self.n_states)) + laplace_smoothing
        for t in range(T - 1):
            A_counts[states[t], states[t + 1]] += 1.0
        self.A = A_counts / np.sum(A_counts, axis=1, keepdims=True)

        # 3. Emission Matrix B
        B_counts = np.zeros((self.n_states, self.n_observations)) + laplace_smoothing
        for t in range(T):
            B_counts[states[t], observations[t]] += 1.0
        self.B = B_counts / np.sum(B_counts, axis=1, keepdims=True)

        self.is_fitted = True
        return self

    def fit_baum_welch(
        self,
        observations: np.ndarray,
        max_iter: int = 50,
        tol: float = 1e-4
    ) -> "CyberShieldHMM":
        """
        Unsupervised Expectation-Maximization (Baum-Welch) parameter estimation.
        Refines A, B, pi directly from observation sequences without requiring state labels.
        """
        T = len(observations)
        N = self.n_states
        M = self.n_observations

        # Initialize with structured symmetric probabilities with diagonal persistence
        np.random.seed(42)
        A = np.eye(N) * 0.7 + np.ones((N, N)) * 0.1
        A = A / np.sum(A, axis=1, keepdims=True)
        B = np.random.uniform(0.2, 0.8, size=(N, M))
        B = B / np.sum(B, axis=1, keepdims=True)
        pi = np.array([0.7, 0.2, 0.1])
        pi = pi / np.sum(pi)

        prev_log_lik = -np.inf

        for iteration in range(max_iter):
            # E-step: Forward-Backward
            alpha, scale = self._forward_scaled(observations, A, B, pi)
            beta = self._backward_scaled(observations, A, B, scale)

            log_lik = -np.sum(np.log(scale))

            # Convergence check
            if abs(log_lik - prev_log_lik) < tol:
                break
            prev_log_lik = log_lik

            # Gamma: state occupancy posterior P(S_t = i | O, lambda)
            gamma = alpha * beta
            gamma = gamma / np.sum(gamma, axis=1, keepdims=True)

            # Xi: transition posterior P(S_t = i, S_{t+1} = j | O, lambda)
            xi = np.zeros((T - 1, N, N))
            for t in range(T - 1):
                ot1 = observations[t + 1]
                denom = np.sum(alpha[t, :, None] * A * B[:, ot1] * beta[t + 1, :])
                if denom > 0:
                    xi[t] = (alpha[t, :, None] * A * B[:, ot1] * beta[t + 1, :]) / denom

            # M-step: Parameter updates
            pi = gamma[0]
            A = np.sum(xi, axis=0) / (np.sum(gamma[:-1], axis=0)[:, None] + 1e-12)
            A = A / np.sum(A, axis=1, keepdims=True)

            for k in range(M):
                mask = (observations == k)
                B[:, k] = np.sum(gamma[mask], axis=0) / (np.sum(gamma, axis=0) + 1e-12)
            B = B / np.sum(B, axis=1, keepdims=True)

        self.pi = pi
        self.A = A
        self.B = B
        self.is_fitted = True
        return self

    def _forward_scaled(
        self,
        obs: np.ndarray,
        A: np.ndarray,
        B: np.ndarray,
        pi: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Forward algorithm with scaling to avoid arithmetic underflow."""
        T = len(obs)
        N = len(pi)
        alpha = np.zeros((T, N))
        scale = np.zeros(T)

        alpha[0] = pi * B[:, obs[0]]
        scale[0] = np.sum(alpha[0]) + 1e-12
        alpha[0] /= scale[0]

        for t in range(1, T):
            alpha[t] = np.dot(alpha[t - 1], A) * B[:, obs[t]]
            scale[t] = np.sum(alpha[t]) + 1e-12
            alpha[t] /= scale[t]

        return alpha, scale

    def _backward_scaled(
        self,
        obs: np.ndarray,
        A: np.ndarray,
        B: np.ndarray,
        scale: np.ndarray
    ) -> np.ndarray:
        """Backward algorithm with scaling."""
        T = len(obs)
        N = len(scale)
        beta = np.zeros((T, self.n_states))
        beta[-1] = 1.0 / scale[-1]

        for t in range(T - 2, -1, -1):
            beta[t] = np.dot(A, B[:, obs[t + 1]] * beta[t + 1]) / scale[t]

        return beta

    def compute_sequence_log_likelihood(self, observations: np.ndarray) -> float:
        """Computes the total sequence log-likelihood log P(O | lambda) using the Forward algorithm."""
        _, scale = self._forward_scaled(observations, self.A, self.B, self.pi)
        return float(-np.sum(np.log(scale)))

    def decode_viterbi(self, observations: np.ndarray) -> Dict[str, Any]:
        """
        Viterbi Algorithm: Finds the optimal hidden state sequence Q* that maximizes P(Q | O, lambda).
        Executed entirely in log space to prevent underflow.
        Returns:
            - best_path: array of inferred state indices (T,)
            - best_log_prob: log probability of optimal path
            - delta_trellis: log state probability trellis (T, N)
            - state_probabilities: normalized posterior state probabilities over time
        """
        T = len(observations)
        N = self.n_states

        log_pi = np.log(np.maximum(self.pi, 1e-12))
        log_A = np.log(np.maximum(self.A, 1e-12))
        log_B = np.log(np.maximum(self.B, 1e-12))

        # Trellis for max log probability: delta[t, i]
        delta = np.zeros((T, N))
        # Backpointers: psi[t, i]
        psi = np.zeros((T, N), dtype=int)

        # Initialization (t = 0)
        delta[0] = log_pi + log_B[:, observations[0]]

        # Recursion (t = 1 to T-1)
        for t in range(1, T):
            for j in range(N):
                temp = delta[t - 1] + log_A[:, j]
                best_i = int(np.argmax(temp))
                psi[t, j] = best_i
                delta[t, j] = temp[best_i] + log_B[j, observations[t]]

        # Termination
        best_last_state = int(np.argmax(delta[-1]))
        best_log_prob = float(delta[-1, best_last_state])

        # Path Backtracking
        best_path = np.zeros(T, dtype=int)
        best_path[-1] = best_last_state
        for t in range(T - 2, -1, -1):
            best_path[t] = psi[t + 1, best_path[t + 1]]

        # Normalized state posteriors per time step for visualization
        # Softmax over delta[t]
        delta_shifted = delta - np.max(delta, axis=1, keepdims=True)
        exp_delta = np.exp(delta_shifted)
        state_probs = exp_delta / np.sum(exp_delta, axis=1, keepdims=True)

        return {
            "best_path": best_path,
            "best_log_prob": round(best_log_prob, 4),
            "state_names": [self.STATE_NAMES[s] for s in best_path],
            "delta_trellis": delta,
            "state_probabilities": state_probs
        }


def partition_into_traffic_windows(df: pd.DataFrame, window_size: int = 25) -> List[pd.DataFrame]:
    """
    Partitions consecutive flow records into sequential monitoring windows.
    Engineering Justification:
      Flow records captured chronologically at the network interface are ingested in buffer windows.
      Each window models an operational session sequence (e.g. 25 flows per monitoring block).
    """
    windows = []
    n_windows = len(df) // window_size
    for i in range(n_windows):
        win_df = df.iloc[i * window_size : (i + 1) * window_size].copy()
        windows.append(win_df)
    return windows


# =============================================================================
# 4. SUPERVISED CLASSIFICATION COMPARISON ENGINE
# =============================================================================

def run_classification_comparison(
    df: pd.DataFrame,
    features: List[str],
    test_size: float = 0.20,
    random_state: int = 42
) -> Dict[str, Any]:
    """
    Trains and evaluates standard CyberShield classification models on the actual network dataset:
      - Logistic Regression (Linear Margin Baseline)
      - Decision Tree Classifier (Single Tree Baseline)
      - Random Forest Classifier (CyberShield specialist architecture)
      - Extra Trees Classifier (Extreme Randomized Trees)
    Returns complete metrics, confusion matrices, and latency benchmarks.
    """
    target_col = "Label" if "Label" in df.columns else df.columns[-1]
    X = df[features].copy().astype(float).values
    y = df[target_col].astype(str).values

    # Clean train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    # Preprocessing with RobustScaler strictly on train partition (leak-free)
    scaler = RobustScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    classifiers = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=random_state),
        "Decision Tree": DecisionTreeClassifier(max_depth=10, random_state=random_state),
        "Random Forest (CyberShield)": RandomForestClassifier(n_estimators=100, max_depth=12, random_state=random_state),
        "Extra Trees": ExtraTreesClassifier(n_estimators=100, max_depth=12, random_state=random_state)
    }

    results = {}
    classes = sorted(list(np.unique(y)))

    for name, clf in classifiers.items():
        t0 = time.time()
        clf.fit(X_train_scaled, y_train)
        fit_time_ms = round((time.time() - t0) * 1000, 2)

        t_infer = time.time()
        y_pred = clf.predict(X_test_scaled)
        infer_latency_ms = round((time.time() - t_infer) / len(X_test) * 1000, 3)

        acc = float(accuracy_score(y_test, y_pred))
        prec_macro = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
        rec_macro = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
        f1_macro = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_test, y_pred, average="weighted", zero_division=0))

        cm = confusion_matrix(y_test, y_pred, labels=classes)
        report = classification_report(y_test, y_pred, labels=classes, output_dict=True, zero_division=0)

        results[name] = {
            "accuracy": round(acc, 4),
            "precision_macro": round(prec_macro, 4),
            "recall_macro": round(rec_macro, 4),
            "f1_macro": round(f1_macro, 4),
            "f1_weighted": round(f1_weighted, 4),
            "fit_time_ms": fit_time_ms,
            "inference_latency_per_sample_ms": infer_latency_ms,
            "confusion_matrix": cm,
            "classification_report": report
        }

    # Format summary table
    summary_rows = []
    for name, m in results.items():
        summary_rows.append({
            "Model Architecture": name,
            "Accuracy": f"{m['accuracy'] * 100:.2f}%",
            "Precision (Macro)": f"{m['precision_macro']:.4f}",
            "Recall (Macro)": f"{m['recall_macro']:.4f}",
            "Macro-F1": f"{m['f1_macro']:.4f}",
            "Weighted-F1": f"{m['f1_weighted']:.4f}",
            "Inference Latency": f"{m['inference_latency_per_sample_ms']} ms",
            "Train Time": f"{m['fit_time_ms']} ms"
        })

    return {
        "classes": classes,
        "results": results,
        "summary_table": pd.DataFrame(summary_rows),
        "test_size": test_size,
        "train_samples": len(X_train),
        "test_samples": len(X_test)
    }


# =============================================================================
# 5. HIGH-AESTHETIC PLOTTING HELPERS (CYBERSHIELD DARK THEME)
# =============================================================================

def style_dark_axis(ax: plt.Axes, title: str = "", xlabel: str = "", ylabel: str = ""):
    """Applies CyberShield dark theme styling to a matplotlib axis."""
    ax.set_facecolor("#161b22")
    if title:
        ax.set_title(title, color="#58a6ff", fontsize=12, pad=10, fontweight="bold")
    if xlabel:
        ax.set_xlabel(xlabel, color="#c9d1d9", fontsize=10, labelpad=8)
    if ylabel:
        ax.set_ylabel(ylabel, color="#c9d1d9", fontsize=10, labelpad=8)
    ax.tick_params(colors="#8b949e", labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#30363d")
    ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")


def plot_pca_clusters(pca_coords: np.ndarray, labels: np.ndarray, pca_centroids: np.ndarray, explained_var: List[float]) -> plt.Figure:
    """Plots 2D PCA cluster visualization with centroids."""
    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#0b0e14")
    style_dark_axis(
        ax,
        title=f"K-Means PCA 2D Flow Clusters (PC1: {explained_var[0]}%, PC2: {explained_var[1]}%)",
        xlabel=f"Principal Component 1 ({explained_var[0]}% Variance)",
        ylabel=f"Principal Component 2 ({explained_var[1]}% Variance)"
    )

    palette = ["#58a6ff", "#3fb950", "#d29922", "#f85149", "#bc8cff", "#f0883e", "#79c0ff", "#56d364"]
    unique_labels = np.unique(labels)

    for i, c in enumerate(unique_labels):
        mask = (labels == c)
        color = palette[i % len(palette)]
        ax.scatter(
            pca_coords[mask, 0],
            pca_coords[mask, 1],
            label=f"Cluster {c} (n={np.sum(mask)})",
            color=color,
            alpha=0.75,
            edgecolors="none",
            s=40
        )

    # Plot Centroids
    ax.scatter(
        pca_centroids[:, 0],
        pca_centroids[:, 1],
        marker="X",
        s=160,
        color="#ffffff",
        edgecolors="#000000",
        linewidths=1.5,
        label="Cluster Centroids",
        zorder=10
    )

    ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig.tight_layout()
    return fig


def plot_confusion_matrix_dark(cm: np.ndarray, classes: List[str], model_name: str) -> plt.Figure:
    """Plots a dark-themed confusion matrix."""
    fig, ax = plt.subplots(figsize=(6, 5), facecolor="#0b0e14")
    ax.set_facecolor("#161b22")
    
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=classes,
        yticklabels=classes,
        ax=ax,
        cbar=False,
        annot_kws={"size": 11, "weight": "bold", "color": "#ffffff"}
    )
    style_dark_axis(ax, title=f"Confusion Matrix: {model_name}", xlabel="Predicted Label", ylabel="Ground Truth Label")
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    fig.tight_layout()
    return fig


def plot_hmm_matrices(A: np.ndarray, B: np.ndarray, state_names: List[str], obs_names: List[str]) -> Tuple[plt.Figure, plt.Figure]:
    """Plots HMM Transition Matrix and Emission Matrix heatmaps."""
    # 1. Transition Matrix
    fig_a, ax_a = plt.subplots(figsize=(6.5, 4.5), facecolor="#0b0e14")
    ax_a.set_facecolor("#161b22")
    sns.heatmap(
        A,
        annot=True,
        fmt=".3f",
        cmap="Greens",
        xticklabels=[s.split(":")[0] for s in state_names],
        yticklabels=[s.split(":")[0] for s in state_names],
        ax=ax_a,
        cbar=True,
        annot_kws={"size": 11, "weight": "bold"}
    )
    style_dark_axis(ax_a, title="HMM State Transition Matrix A: P(S_{t+1} | S_t)", xlabel="Target State S_{t+1}", ylabel="Source State S_t")
    fig_a.tight_layout()

    # 2. Emission Matrix
    fig_b, ax_b = plt.subplots(figsize=(7.5, 4.5), facecolor="#0b0e14")
    ax_b.set_facecolor("#161b22")
    sns.heatmap(
        B,
        annot=True,
        fmt=".3f",
        cmap="Purples",
        xticklabels=[o.split(":")[0] for o in obs_names],
        yticklabels=[s.split(":")[0] for s in state_names],
        ax=ax_b,
        cbar=True,
        annot_kws={"size": 11, "weight": "bold"}
    )
    style_dark_axis(ax_b, title="HMM Emission Probability Matrix B: P(O_t | S_t)", xlabel="Observable Event O_t", ylabel="Hidden State S_t")
    fig_b.tight_layout()

    return fig_a, fig_b

