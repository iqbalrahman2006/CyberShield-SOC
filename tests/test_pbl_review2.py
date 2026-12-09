"""
test_pbl_review2.py
Automated unit tests for PBL-II Project Review-2 Evaluation Engine
CyberShield SOC: Enterprise Defensive AI Operations (20 Marks Total)
"""

import os
import json
import pytest
import numpy as np
import pandas as pd

from review2.review2_utils import (
    load_cybershield_dataset,
    get_dataset_metadata,
    run_kmeans_clustering,
    compute_kmeans_elbow_curve,
    CyberShieldHMM,
    partition_into_traffic_windows,
    run_classification_comparison
)
from review2.hierarchical_clustering import run_hierarchical_clustering
from review2.viterbi_algorithm import ViterbiTrellisDecoder
from review2.result_interpretation import generate_review2_evaluation_artifacts


@pytest.fixture(scope="module")
def dataset_artifacts():
    raw_df, cleaned_df = load_cybershield_dataset()
    meta = get_dataset_metadata(raw_df, cleaned_df)
    return raw_df, cleaned_df, meta


# =============================================================================
# COMPONENT 1: Problem Identification & Dataset Selection (4 Marks)
# =============================================================================
def test_component1_problem_and_dataset(dataset_artifacts):
    raw_df, cleaned_df, meta = dataset_artifacts

    # 1. Dataset Dimensions
    assert meta["total_rows"] == 500
    assert meta["total_cols"] == 16
    assert meta["cleaned_nulls"] == 0
    assert meta["duplicate_rows"] == 0

    # 2. Features and Target
    assert meta["target_column"] == "Label"
    assert len(meta["target_classes"]) == 4
    assert "BENIGN" in meta["target_classes"]
    assert "DDoS" in meta["target_classes"]
    assert len(meta["ml_features"]) == 10

    # 3. Class Imbalance
    assert meta["benign_pct"] > 50.0
    assert meta["imbalance_ratio"] > 1.0

    # 4. Feature Catalog
    catalog = meta["feature_catalog"]
    assert len(catalog) == 16
    assert "Flow Duration" in catalog
    assert "SYN Flag Count" in catalog
    assert "ACK Flag Count" in catalog


# =============================================================================
# COMPONENT 2: Implementation of Clustering Algorithm (4 Marks)
# =============================================================================
def test_component2_kmeans_clustering(dataset_artifacts):
    _, cleaned_df, meta = dataset_artifacts
    features = meta["ml_features"]

    # 1. Execute K-Means (k=3)
    res = run_kmeans_clustering(cleaned_df, features, n_clusters=3, scaler_type="RobustScaler", random_state=42)

    assert res["n_clusters"] == 3
    assert len(res["cluster_labels"]) == 500
    assert len(res["cluster_sizes"]) == 3
    assert sum(res["cluster_sizes"].values()) == 500

    # 2. Unsupervised Metrics
    assert -1.0 <= res["silhouette_score"] <= 1.0
    assert res["davies_bouldin_index"] > 0.0
    assert res["calinski_harabasz_score"] > 0.0
    assert res["inertia"] > 0.0

    # 3. PCA 2D Projection
    assert res["pca_coords"].shape == (500, 2)
    assert res["pca_centroids"].shape == (3, 2)
    assert len(res["pca_explained_variance"]) == 2

    # 4. Alignment Metrics
    align = res["alignment_summary"]
    assert "contingency_matrix" in align
    assert 0.0 <= align["cluster_purity"] <= 1.0
    assert -1.0 <= align["adjusted_rand_index"] <= 1.0

    # 5. Elbow Curve
    elbow_df = compute_kmeans_elbow_curve(cleaned_df, features, k_range=range(2, 5))
    assert len(elbow_df) == 3
    assert "Inertia" in elbow_df.columns
    assert "Silhouette Score" in elbow_df.columns


# =============================================================================
# COMPONENT 3: Implementation of Hidden Markov Model (4 Marks)
# =============================================================================
def test_component3_hidden_markov_model(dataset_artifacts):
    _, cleaned_df, _ = dataset_artifacts

    # 1. Discrete Observation Mapping
    obs = CyberShieldHMM.discretize_dataset(cleaned_df)
    assert len(obs) == 500
    assert set(np.unique(obs)).issubset({0, 1, 2, 3})

    # 2. HMM Parameter Estimation (Empirical)
    hmm = CyberShieldHMM(n_states=3, n_observations=4)
    labels = cleaned_df["Label"].values
    hmm.fit_supervised_empirical(obs, labels, laplace_smoothing=1.0)

    # Transition matrix A: stochastic matrix (rows sum to 1)
    np.testing.assert_allclose(np.sum(hmm.A, axis=1), np.ones(3), rtol=1e-5)

    # Emission matrix B: stochastic matrix (rows sum to 1)
    np.testing.assert_allclose(np.sum(hmm.B, axis=1), np.ones(3), rtol=1e-5)

    # Initial state distribution pi: sums to 1
    np.testing.assert_allclose(np.sum(hmm.pi), 1.0, rtol=1e-5)

    # 3. Forward Sequence Log-Likelihood
    window_obs = obs[:25]
    log_lik = hmm.compute_sequence_log_likelihood(window_obs)
    assert not np.isnan(log_lik)

    # 4. Viterbi Decoding
    viterbi_res = hmm.decode_viterbi(window_obs)
    assert len(viterbi_res["best_path"]) == 25
    assert set(np.unique(viterbi_res["best_path"])).issubset({0, 1, 2})
    assert viterbi_res["best_log_prob"] < 0.0

    # 5. Baum-Welch Estimation
    hmm_bw = CyberShieldHMM(n_states=3, n_observations=4)
    hmm_bw.fit_baum_welch(obs[:100], max_iter=5)
    np.testing.assert_allclose(np.sum(hmm_bw.A, axis=1), np.ones(3), rtol=1e-4)


# =============================================================================
# COMPONENT 4: Comparative Performance Analysis (4 Marks)
# =============================================================================
def test_component4_comparative_analysis(dataset_artifacts):
    _, cleaned_df, meta = dataset_artifacts
    features = meta["ml_features"]

    comp_res = run_classification_comparison(cleaned_df, features, test_size=0.20, random_state=42)

    assert "results" in comp_res
    assert len(comp_res["results"]) == 4
    for model_name in ["Logistic Regression", "Decision Tree", "Random Forest (CyberShield)", "Extra Trees"]:
        m = comp_res["results"][model_name]
        assert 0.0 <= m["accuracy"] <= 1.0
        assert 0.0 <= m["f1_macro"] <= 1.0
        assert m["confusion_matrix"].shape == (4, 4)
        assert m["fit_time_ms"] >= 0.0


# =============================================================================
# COMPONENT 5: Result Interpretation & Presentation (4 Marks)
# =============================================================================
def test_component5_result_interpretation():
    artifacts = generate_review2_evaluation_artifacts()

    assert "metadata" in artifacts
    assert "clustering" in artifacts
    assert "hmm" in artifacts
    assert "classification" in artifacts

    assert artifacts["clustering"]["silhouette_score"] > 0.0
    assert len(artifacts["hmm"]["best_path"]) == 25
    assert "Random Forest (CyberShield)" in artifacts["classification"]["results"]


# =============================================================================
# ADDITIONAL TESTS: Hierarchical Clustering & Standalone Viterbi Trellis
# =============================================================================
def test_hierarchical_clustering_module(dataset_artifacts):
    _, cleaned_df, meta = dataset_artifacts
    features = meta["ml_features"]

    res = run_hierarchical_clustering(
        cleaned_df,
        features,
        n_clusters=3,
        linkage_method="ward",
        affinity_metric="euclidean",
        scaler_type="RobustScaler"
    )

    assert res["n_clusters"] == 3
    assert res["linkage_method"] == "ward"
    assert len(res["cluster_labels"]) == 500
    assert len(res["cluster_sizes"]) == 3
    assert sum(res["cluster_sizes"].values()) == 500
    assert -1.0 <= res["silhouette_score"] <= 1.0
    assert res["davies_bouldin_index"] > 0.0
    assert res["calinski_harabasz_score"] > 0.0
    assert 0.0 <= res["cophenetic_correlation"] <= 1.0
    assert res["linkage_matrix"].shape == (499, 4)
    assert res["pca_coords"].shape == (500, 2)
    assert 0.0 <= res["alignment_summary"]["cluster_purity"] <= 1.0


def test_standalone_viterbi_trellis_module(dataset_artifacts):
    _, cleaned_df, _ = dataset_artifacts

    obs = CyberShieldHMM.discretize_dataset(cleaned_df)
    labels = cleaned_df["Label"].values

    hmm = CyberShieldHMM(n_states=3, n_observations=4)
    hmm.fit_supervised_empirical(obs, labels, laplace_smoothing=1.0)

    decoder = ViterbiTrellisDecoder(pi=hmm.pi, A=hmm.A, B=hmm.B)

    window_obs = obs[:25]
    result = decoder.decode(window_obs)

    assert len(result["best_path"]) == 25
    assert len(result["best_path_names"]) == 25
    assert result["trellis_delta"].shape == (25, 3)
    assert result["backpointer_psi"].shape == (25, 3)
    assert result["best_log_prob"] < 0.0
    assert result["state_posteriors"].shape == (25, 3)

    fwd_ll = decoder.compute_forward_log_likelihood(window_obs)
    assert not np.isnan(fwd_ll)


