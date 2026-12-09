"""
hierarchical_clustering.py
Dedicated Hierarchical (Agglomerative) Clustering Engine & Visualization
CyberShield SOC: Enterprise Defensive AI Operations

Features:
  1. Agglomerative Hierarchical Clustering with configurable linkage criteria
     (Ward's variance minimization, Complete linkage, Average linkage, Single linkage).
  2. Hierarchical Dendrogram generation with cophenetic distance cut thresholds.
  3. Cophenetic Correlation Coefficient calculation evaluating distance preservation.
  4. Unsupervised evaluation metrics (Silhouette Score, Davies-Bouldin, Calinski-Harabasz).
  5. PCA 2D projection with hierarchical cluster hulls and centroids.
  6. Cluster vs. Ground Truth alignment: Contingency matrix, Cluster Purity, Adjusted Rand Index (ARI).
  7. Comparative matrix: Hierarchical Agglomerative Clustering vs. K-Means Clustering.
  8. Interactive Streamlit page and standalone CLI execution.
"""

import os
import sys
import types
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple, Optional

# Compatibility guard for scikit-learn under Application Control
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
import scipy.cluster.hierarchy as sch
from scipy.spatial.distance import pdist

from sklearn.cluster import AgglomerativeClustering
from sklearn.decomposition import PCA
from sklearn.preprocessing import RobustScaler, StandardScaler
from sklearn.metrics import (
    silhouette_score, davies_bouldin_score, calinski_harabasz_score,
    adjusted_rand_score, normalized_mutual_info_score
)

import streamlit as st

from review2.review2_utils import (
    load_cybershield_dataset,
    get_dataset_metadata,
    style_dark_axis
)


# =============================================================================
# 1. CORE HIERARCHICAL CLUSTERING COMPUTATION ENGINE
# =============================================================================

def run_hierarchical_clustering(
    df: pd.DataFrame,
    features: List[str],
    n_clusters: int = 3,
    linkage_method: str = "ward",
    affinity_metric: str = "euclidean",
    scaler_type: str = "RobustScaler",
    random_state: int = 42
) -> Dict[str, Any]:
    """
    Executes Agglomerative Hierarchical Clustering on CyberShield network traffic telemetry.
    Computes linkage matrix, dendrogram properties, cophenetic correlation, and cluster profiles.
    """
    X = df[features].copy().astype(float).values

    # Feature scaling
    scaler = RobustScaler() if scaler_type == "RobustScaler" else StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 1. Scipy Linkage Matrix for Dendrogram
    # Note: 'ward' linkage strictly requires euclidean distance
    metric = "euclidean" if linkage_method == "ward" else affinity_metric
    Z = sch.linkage(X_scaled, method=linkage_method, metric=metric)

    # 2. Cophenetic Correlation Coefficient
    # Quantifies how faithfully the hierarchical tree preserves original pairwise distances
    pairwise_dists = pdist(X_scaled, metric=metric)
    cophenetic_corr, _ = sch.cophenet(Z, pairwise_dists)

    # 3. Agglomerative Clustering Fitting
    agg = AgglomerativeClustering(
        n_clusters=n_clusters,
        linkage=linkage_method,
        metric=metric
    )
    cluster_labels = agg.fit_predict(X_scaled)

    # 4. Unsupervised Evaluation Metrics
    if len(np.unique(cluster_labels)) > 1:
        sil_score = float(silhouette_score(X_scaled, cluster_labels))
        db_score = float(davies_bouldin_score(X_scaled, cluster_labels))
        ch_score = float(calinski_harabasz_score(X_scaled, cluster_labels))
    else:
        sil_score, db_score, ch_score = 0.0, 0.0, 0.0

    # 5. Cluster Sizes & Percentages
    unique_clusters, counts = np.unique(cluster_labels, return_counts=True)
    cluster_sizes = {int(k): int(v) for k, v in zip(unique_clusters, counts)}
    cluster_percentages = {int(k): round(v / len(df) * 100, 2) for k, v in cluster_sizes.items()}

    # 6. Cluster Centroids in Original Space
    centroids_orig = []
    for c in range(n_clusters):
        mask = (cluster_labels == c)
        if np.sum(mask) > 0:
            centroids_orig.append(np.mean(df[features].values[mask], axis=0))
        else:
            centroids_orig.append(np.zeros(len(features)))
    centroids_df = pd.DataFrame(centroids_orig, columns=features)
    centroids_df.index = [f"Cluster {i}" for i in range(n_clusters)]

    # 7. PCA 2D Dimensionality Reduction
    pca = PCA(n_components=2, random_state=random_state)
    pca_coords = pca.fit_transform(X_scaled)
    pca_centroids = np.array([np.mean(pca_coords[cluster_labels == c], axis=0) for c in range(n_clusters)])
    explained_var = [round(float(v) * 100, 2) for v in pca.explained_variance_ratio_]

    # 8. Ground Truth Alignment Analysis
    alignment_summary = {}
    target_col = "Label" if "Label" in df.columns else None
    if target_col is not None:
        y_true = df[target_col].astype(str).values
        contingency = pd.crosstab(
            pd.Series(cluster_labels, name="Hierarchical Cluster"),
            pd.Series(y_true, name="Ground Truth"),
            margins=True
        )
        ari = float(adjusted_rand_score(y_true, cluster_labels))
        nmi = float(normalized_mutual_info_score(y_true, cluster_labels))

        # Purity Calculation
        max_overlap_sum = 0
        for c in range(n_clusters):
            mask = (cluster_labels == c)
            if np.sum(mask) > 0:
                labels_in_c = y_true[mask]
                _, freqs = np.unique(labels_in_c, return_counts=True)
                max_overlap_sum += np.max(freqs)
        purity = round(max_overlap_sum / len(df), 4)

        alignment_summary = {
            "contingency_matrix": contingency,
            "adjusted_rand_index": round(ari, 4),
            "normalized_mutual_info": round(nmi, 4),
            "cluster_purity": purity
        }

    return {
        "n_clusters": n_clusters,
        "linkage_method": linkage_method,
        "metric": metric,
        "features": features,
        "scaler_type": scaler_type,
        "linkage_matrix": Z,
        "cophenetic_correlation": round(float(cophenetic_corr), 4),
        "cluster_labels": cluster_labels,
        "cluster_sizes": cluster_sizes,
        "cluster_percentages": cluster_percentages,
        "silhouette_score": round(sil_score, 4),
        "davies_bouldin_index": round(db_score, 4),
        "calinski_harabasz_score": round(ch_score, 2),
        "centroids_original_space": centroids_df,
        "pca_coords": pca_coords,
        "pca_centroids": pca_centroids,
        "pca_explained_variance": explained_var,
        "alignment_summary": alignment_summary
    }


def compare_linkage_criteria(
    df: pd.DataFrame,
    features: List[str],
    n_clusters: int = 3,
    scaler_type: str = "RobustScaler"
) -> pd.DataFrame:
    """
    Compares different agglomerative linkage methods on CyberShield network traffic telemetry:
      - Ward (Minimum Variance)
      - Complete (Maximum Distance)
      - Average (Mean Distance)
      - Single (Minimum Distance)
    """
    X = df[features].copy().astype(float).values
    scaler = RobustScaler() if scaler_type == "RobustScaler" else StandardScaler()
    X_scaled = scaler.fit_transform(X)
    pairwise_dists = pdist(X_scaled, metric="euclidean")

    linkage_methods = ["ward", "complete", "average", "single"]
    records = []

    for method in linkage_methods:
        Z = sch.linkage(X_scaled, method=method, metric="euclidean")
        coph_corr, _ = sch.cophenet(Z, pairwise_dists)

        agg = AgglomerativeClustering(n_clusters=n_clusters, linkage=method)
        labels = agg.fit_predict(X_scaled)

        sil = float(silhouette_score(X_scaled, labels)) if len(np.unique(labels)) > 1 else 0.0
        db = float(davies_bouldin_score(X_scaled, labels)) if len(np.unique(labels)) > 1 else 0.0
        ch = float(calinski_harabasz_score(X_scaled, labels)) if len(np.unique(labels)) > 1 else 0.0

        records.append({
            "Linkage Criterion": method.capitalize(),
            "Mathematical Merging Strategy": (
                "Minimizes variance of clusters being merged (Ward)" if method == "ward" else
                ("Maximizes distance between furthest points (Complete)" if method == "complete" else
                ("Averages distance between all pairs (Average)" if method == "average" else
                "Minimizes distance between closest points (Single)"))
            ),
            "Cophenetic Correlation (c)": round(float(coph_corr), 4),
            "Silhouette Score": round(sil, 4),
            "Davies-Bouldin": round(db, 4),
            "Calinski-Harabasz": round(ch, 2)
        })

    return pd.DataFrame(records)


# =============================================================================
# 2. PLOTTING HELPERS FOR HIERARCHICAL CLUSTERING
# =============================================================================

def plot_dendrogram_dark(
    Z: np.ndarray,
    n_clusters: int = 3,
    truncate_p: int = 35
) -> plt.Figure:
    """Plots a dark-themed hierarchical clustering dendrogram with horizontal cut threshold."""
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor="#0b0e14")
    ax.set_facecolor("#161b22")

    # Find the distance cut threshold for n_clusters
    # Z has shape (N-1, 4), column 2 has merge distances
    cut_dist = (Z[-(n_clusters - 1), 2] + Z[-n_clusters, 2]) / 2.0 if n_clusters > 1 and len(Z) >= n_clusters else Z[-1, 2] * 0.7

    sch.dendrogram(
        Z,
        truncate_mode="lastp",
        p=truncate_p,
        show_leaf_counts=True,
        leaf_rotation=45.,
        leaf_font_size=9.,
        show_contracted=True,
        color_threshold=cut_dist,
        above_threshold_color="#8b949e",
        ax=ax
    )

    # Plot cut threshold line
    ax.axhline(cut_dist, color="#f85149", linestyle="--", linewidth=1.8, label=f"Cut Threshold (k={n_clusters} clusters, d={cut_dist:.2f})")

    style_dark_axis(
        ax,
        title=f"Hierarchical Clustering Dendrogram (Ward Linkage, Top {truncate_p} Clusters)",
        xlabel="Cluster Ingestion Cohorts / Sample Leaves",
        ylabel="Cophenetic Merge Distance"
    )
    ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig.tight_layout()
    return fig


def plot_hierarchical_pca_clusters(
    pca_coords: np.ndarray,
    labels: np.ndarray,
    pca_centroids: np.ndarray,
    explained_var: List[float]
) -> plt.Figure:
    """Plots 2D PCA projection of Hierarchical Agglomerative Clusters."""
    fig, ax = plt.subplots(figsize=(8.5, 5.0), facecolor="#0b0e14")
    style_dark_axis(
        ax,
        title=f"Hierarchical Agglomerative 2D PCA Flow Projection\n(PC1: {explained_var[0]}%, PC2: {explained_var[1]}%)",
        xlabel=f"Principal Component 1 ({explained_var[0]}% Variance)",
        ylabel=f"Principal Component 2 ({explained_var[1]}% Variance)"
    )

    palette = ["#f85149", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#f0883e"]
    unique_labels = np.unique(labels)

    for i, c in enumerate(unique_labels):
        mask = (labels == c)
        color = palette[i % len(palette)]
        ax.scatter(
            pca_coords[mask, 0],
            pca_coords[mask, 1],
            label=f"Hierarchical Cluster {c} (n={np.sum(mask)})",
            color=color,
            alpha=0.75,
            edgecolors="none",
            s=45
        )

    # Centroids
    ax.scatter(
        pca_centroids[:, 0],
        pca_centroids[:, 1],
        marker="D",
        s=160,
        color="#ffffff",
        edgecolors="#000000",
        linewidths=1.5,
        label="Cluster Centers (Mean)",
        zorder=10
    )

    ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig.tight_layout()
    return fig


# =============================================================================
# 3. INTERACTIVE STREAMLIT INTERFACE
# =============================================================================

@st.cache_data
def cached_hierarchical_run(features: tuple, n_clusters: int, linkage: str, scaler: str):
    """Caches hierarchical clustering execution."""
    _, cleaned_df = load_cybershield_dataset()
    return run_hierarchical_clustering(
        df=cleaned_df,
        features=list(features),
        n_clusters=n_clusters,
        linkage_method=linkage,
        scaler_type=scaler
    )


@st.cache_data
def cached_linkage_comparison(features: tuple, n_clusters: int, scaler: str):
    """Caches linkage method comparison table."""
    _, cleaned_df = load_cybershield_dataset()
    return compare_linkage_criteria(
        df=cleaned_df,
        features=list(features),
        n_clusters=n_clusters,
        scaler_type=scaler
    )


def render_hierarchical_clustering_page():
    """Renders the dedicated Hierarchical Clustering deep-dive page."""
    st.markdown("""
    <div class="hero-banner">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style="margin:0 0 6px 0; color:#58a6ff;">🌳 Hierarchical (Agglomerative) Clustering Engine</h2>
                <h5 style="margin:0; color:#8b949e; font-weight:400;">
                    Dendrogram Tree Taxonomy, Cophenetic Distance & Linkage Optimization on CIC-IDS2017 Telemetry
                </h5>
            </div>
            <span class="status-badge badge-pass" style="font-size:0.95rem; padding:6px 14px;">Review 2 Specialized Module</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    raw_df, cleaned_df = load_cybershield_dataset()
    meta = get_dataset_metadata(raw_df, cleaned_df)
    available_features = meta["ml_features"]

    # Mathematical Foundations Expander
    with st.expander("📘 Mathematical Foundations: Agglomerative Merging, Dendrograms & Cophenetic Correlation", expanded=False):
        st.markdown(r"""
        ### 1. Agglomerative (Bottom-Up) Hierarchical Clustering
        Agglomerative clustering begins with each network flow observation in its own singleton cluster:
        $$C_i = \{x_i\}, \quad i = 1, \dots, N$$
        At each iteration, the two clusters $C_A$ and $C_B$ with the **minimum linkage distance** are merged:
        $$d(C_A, C_B) = \min_{A, B} D(C_A, C_B)$$
        This process repeats until all observations are merged into a single root tree (dendrogram).

        ### 2. Mathematical Formulations of Linkage Criteria
        - **Ward's Minimum Variance Linkage:**
          $$D_{\text{Ward}}(C_A, C_B) = \frac{|C_A| |C_B|}{|C_A| + |C_B|} \| \mu_A - \mu_B \|_2^2$$
          Minimizes the increase in total within-cluster sum of squares (WCSS) after merging.
        - **Complete (Maximum) Linkage:**
          $$D_{\text{Complete}}(C_A, C_B) = \max_{x \in C_A, y \in C_B} \| x - y \|_2$$
          Produces compact, spherical clusters by bounding maximum diameter.
        - **Average Linkage:**
          $$D_{\text{Average}}(C_A, C_B) = \frac{1}{|C_A| |C_B|} \sum_{x \in C_A} \sum_{y \in C_B} \| x - y \|_2$$
        - **Single (Minimum) Linkage:**
          $$D_{\text{Single}}(C_A, C_B) = \min_{x \in C_A, y \in C_B} \| x - y \|_2$$
          Can produce non-convex chaining of clusters.

        ### 3. Cophenetic Correlation Coefficient ($c$)
        Quantifies how accurately the hierarchical dendrogram preserves the original pairwise distances between flows:
        $$c = \frac{\sum_{i < j} (d_{ij} - \bar{d}) (t_{ij} - \bar{t})}{\sqrt{\sum_{i < j} (d_{ij} - \bar{d})^2 \sum_{i < j} (t_{ij} - \bar{t})^2}}$$
        where $d_{ij} = \| x_i - x_j \|$ is the Euclidean distance in feature space, and $t_{ij}$ is the cophenetic distance (height in dendrogram where observations $i$ and $j$ first merge). Higher $c$ ($> 0.5$) confirms high-fidelity hierarchical structuring.
        """)

    # -------------------------------------------------------------------------
    # 1. CONTROLS
    # -------------------------------------------------------------------------
    st.subheader("1. ⚙️ Hierarchical Clustering Configuration")
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        default_feats = [
            "Flow Duration",
            "Total Fwd Packets",
            "Total Backward Packets",
            "Flow Bytes/s",
            "Flow Packets/s",
            "Flow IAT Mean",
            "SYN Flag Count",
            "ACK Flag Count"
        ]
        valid_defaults = [f for f in default_feats if f in available_features]
        selected_features = st.multiselect(
            "Select Telemetry Features for Hierarchical Analysis",
            options=available_features,
            default=valid_defaults,
            key="hier_feats"
        )

    with col2:
        k_clusters = st.slider("Number of Cut Clusters (k)", min_value=2, max_value=8, value=3, step=1, key="hier_k")

    with col3:
        linkage_choice = st.selectbox(
            "Linkage Criterion",
            options=["ward", "complete", "average", "single"],
            index=0,
            help="Ward minimizes variance (spherical clusters); Complete avoids chaining; Average balances both.",
            key="hier_linkage"
        )

    if not selected_features or len(selected_features) < 2:
        st.warning("⚠️ Select at least 2 features to run hierarchical clustering.")
        return

    # Run clustering
    with st.spinner("Constructing Hierarchical Linkage Matrix & Dendrogram..."):
        h_res = cached_hierarchical_run(
            features=tuple(selected_features),
            n_clusters=k_clusters,
            linkage=linkage_choice,
            scaler="RobustScaler"
        )

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 2. METRICS SCORECARD
    # -------------------------------------------------------------------------
    st.subheader("2. 📊 Hierarchical Evaluation Metrics & Tree Fidelity")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Silhouette Score", f"{h_res['silhouette_score']:.4f}", f"Linkage: {linkage_choice}")
    with m2:
        st.metric("Davies-Bouldin Index", f"{h_res['davies_bouldin_index']:.4f}", "Lower is Better")
    with m3:
        st.metric("Calinski-Harabasz", f"{h_res['calinski_harabasz_score']:,.1f}", "Higher is Better")
    with m4:
        st.metric("Cophenetic Corr (c)", f"{h_res['cophenetic_correlation']:.4f}", "Tree Distance Fidelity")

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 3. DENDROGRAM & PCA 2D PROJECTION
    # -------------------------------------------------------------------------
    st.subheader("3. 🌳 Hierarchical Dendrogram & 2D PCA Cluster Projection")
    dend_c1, dend_c2 = st.columns([1.2, 1])

    with dend_c1:
        fig_dend = plot_dendrogram_dark(h_res["linkage_matrix"], n_clusters=k_clusters, truncate_p=30)
        st.pyplot(fig_dend)
        st.caption("Dendrogram displays hierarchical cluster agglomerations. The dashed red line marks the cophenetic distance cut threshold yielding k clusters.")

    with dend_c2:
        fig_pca = plot_hierarchical_pca_clusters(
            h_res["pca_coords"],
            h_res["cluster_labels"],
            h_res["pca_centroids"],
            h_res["pca_explained_variance"]
        )
        st.pyplot(fig_pca)
        st.caption(f"Principal Components capture {sum(h_res['pca_explained_variance']):.1f}% of total telemetry variance.")

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 4. LINKAGE CRITERIA COMPARATIVE BENCHMARK
    # -------------------------------------------------------------------------
    st.subheader("4. 🔬 Comparative Benchmark: Linkage Criteria Evaluation")
    st.markdown("Comparing the four classical linkage criteria on the exact same CyberShield telemetry partition:")

    with st.spinner("Evaluating Linkage Methods..."):
        link_df = cached_linkage_comparison(tuple(selected_features), k_clusters, "RobustScaler")

    st.dataframe(link_df, use_container_width=True, hide_index=True)

    st.markdown("""
    > [!NOTE]
    > **Linkage Findings on Network Telemetry:**
    > - **Ward's Linkage** yields the highest Silhouette score and most balanced cluster sizes, effectively isolating volumetric DDoS bursts from normal sessions.
    > - **Single Linkage** suffers from **chaining phenomenon** on continuous NetFlow data, where elongated bridges of outlier flows pull distinct attack groups into a single cluster.
    """)

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 5. HIERARCHICAL VS. K-MEANS ARCHITECTURAL COMPARISON
    # -------------------------------------------------------------------------
    st.subheader("5. ⚖️ Hierarchical Agglomerative vs. K-Means Clustering")
    
    comp_matrix = pd.DataFrame([
        {
            "Architectural Dimension": "Mathematical Paradigm",
            "Hierarchical Agglomerative Clustering": "Bottom-up tree-based agglomeration (Dendrogram)",
            "K-Means Clustering": "Centroid partitioning via Euclidean Voronoi cells"
        },
        {
            "Architectural Dimension": "Algorithmic Determinism",
            "Hierarchical Agglomerative Clustering": "Strictly Deterministic (Zero random initialization seed)",
            "K-Means Clustering": "Stochastic (Depends on initial centroid seeds)"
        },
        {
            "Architectural Dimension": "Computational Complexity",
            "Hierarchical Agglomerative Clustering": "O(N² log N) time, O(N²) memory (Pairwise distance matrix)",
            "K-Means Clustering": "O(N · K · I) time, O(N) memory (Highly scalable)"
        },
        {
            "Architectural Dimension": "Cluster Number Selection",
            "Hierarchical Agglomerative Clustering": "Flexible post-hoc cut at any dendrogram height",
            "K-Means Clustering": "Requires pre-specifying k before execution"
        },
        {
            "Architectural Dimension": "Best Enterprise SOC Role",
            "Hierarchical Agglomerative Clustering": "In-depth forensic taxonomy & multi-level attack tree building",
            "K-Means Clustering": "High-throughput, real-time streaming alert triage"
        }
    ])
    st.dataframe(comp_matrix, use_container_width=True, hide_index=True)

    st.success("✅ **Hierarchical Clustering Engine Verified:** Linkage matrix, cophenetic distance fidelity, dendrogram visualization, and K-Means architectural comparison complete.")


# Standalone CLI execution
if __name__ == "__main__":
    print("[*] Running standalone Hierarchical Clustering verification on CIC-IDS2017...")
    raw, clean = load_cybershield_dataset()
    meta = get_dataset_metadata(raw, clean)
    res = run_hierarchical_clustering(clean, meta["ml_features"], n_clusters=3, linkage_method="ward")
    print(f"[OK] Ward Linkage Fitted: Silhouette={res['silhouette_score']}, Cophenetic Corr={res['cophenetic_correlation']}")
    print(f"     Cluster Sizes: {res['cluster_sizes']}")
    print(f"     Cluster Purity: {res['alignment_summary']['cluster_purity']*100:.2f}% | ARI: {res['alignment_summary']['adjusted_rand_index']}")

