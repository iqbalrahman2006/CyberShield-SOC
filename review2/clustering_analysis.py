"""
clustering_analysis.py
Component 2: Implementation of Clustering Algorithm (4 Marks)
CyberShield SOC: Enterprise Defensive AI Operations
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from review2.review2_utils import (
    load_cybershield_dataset,
    get_dataset_metadata,
    run_kmeans_clustering,
    compute_kmeans_elbow_curve,
    plot_pca_clusters,
    style_dark_axis
)


@st.cache_data
def cached_clustering_run(features: tuple, n_clusters: int, scaler_type: str, random_state: int):
    """Caches clustering execution to make UI transitions fast."""
    _, cleaned_df = load_cybershield_dataset()
    return run_kmeans_clustering(
        df=cleaned_df,
        features=list(features),
        n_clusters=n_clusters,
        scaler_type=scaler_type,
        random_state=random_state
    )


@st.cache_data
def cached_elbow_curve(features: tuple, scaler_type: str):
    """Caches elbow curve computation across k=2 to 8."""
    _, cleaned_df = load_cybershield_dataset()
    return compute_kmeans_elbow_curve(
        df=cleaned_df,
        features=list(features),
        k_range=range(2, 9),
        scaler_type=scaler_type
    )


def render_clustering_page():
    """Renders Component 2: Implementation of Clustering Algorithm."""
    st.markdown("""
    <div class="hero-banner">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style="margin:0 0 6px 0; color:#58a6ff;">🔬 Component 2: Implementation of Clustering Algorithm</h2>
                <h5 style="margin:0; color:#8b949e; font-weight:400;">
                    Unsupervised K-Means Behavioral Clustering on CyberShield Network Flow Telemetry (4 Marks)
                </h5>
            </div>
            <span class="status-badge badge-pass" style="font-size:0.95rem; padding:6px 14px;">Rubric Weight: 4 Marks</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    raw_df, cleaned_df = load_cybershield_dataset()
    meta = get_dataset_metadata(raw_df, cleaned_df)
    available_features = meta["ml_features"]

    # Theoretical Foundations Deep-Dive Expander
    with st.expander("📘 Mathematical Foundations: K-Means Clustering, Inertia, Silhouette & PCA Mathematics", expanded=False):
        st.markdown(r"""
        ### 1. Mathematical Formulation of K-Means Clustering
        Given a dataset of $N$ network flow vectors $X = \{x_1, x_2, \dots, x_N\} \subset \mathbb{R}^D$, K-Means partitions the observations into $K$ disjoint clusters $C = \{C_1, C_2, \dots, C_K\}$ by minimizing the **Within-Cluster Sum of Squares (WCSS)** or **Inertia**:
        $$J(C, \mu) = \sum_{k=1}^K \sum_{x \in C_k} \| x - \mu_k \|_2^2$$
        where $\mu_k = \frac{1}{|C_k|} \sum_{x \in C_k} x$ denotes the coordinate mean (centroid) of cluster $k$.

        ### 2. Lloyd's Optimization Steps
        1. **Expectation (Assignment) Step:** Each point $x_i$ is mapped to the cluster with the closest Euclidean distance:
           $$c^{(i)} = \arg\min_{1 \le j \le K} \| x_i - \mu_j \|_2^2$$
        2. **Maximization (Update) Step:** Centroid positions are recomputed to reflect the geometric center of newly assigned points:
           $$\mu_j^{(t+1)} = \frac{\sum_{i=1}^N \mathbb{I}(c^{(i)} = j) x_i}{\sum_{i=1}^N \mathbb{I}(c^{(i)} = j)}$$
        3. **Convergence Guarantee:** The objective function $J$ monotonically decreases at every iteration, converging to a local minimum in finite steps.

        ### 3. Silhouette Coefficient Mathematical Derivation
        For each network flow sample $i \in C_I$:
        - **Intra-cluster cohesion:** $a(i) = \frac{1}{|C_I| - 1} \sum_{j \in C_I, j \neq i} \| x_i - x_j \|_2$
        - **Nearest-cluster separation:** $b(i) = \min_{J \neq I} \frac{1}{|C_J|} \sum_{j \in C_J} \| x_i - x_j \|_2$
        - **Silhouette Score:**
          $$s(i) = \frac{b(i) - a(i)}{\max(a(i), b(i))}, \quad s(i) \in [-1, +1]$$
        The global Silhouette score is the empirical mean $S = \frac{1}{N} \sum_{i=1}^N s(i)$. Higher values ($> 0.3$) indicate dense, well-separated clusters.

        ### 4. Davies-Bouldin Index ($DB$)
        $$DB = \frac{1}{K} \sum_{i=1}^K \max_{j \neq i} \left( \frac{\sigma_i + \sigma_j}{d(\mu_i, \mu_j)} \right)$$
        where $\sigma_i$ is the average distance of points in cluster $i$ to centroid $\mu_i$, and $d(\mu_i, \mu_j)$ is the distance between centroids. **Lower values indicate superior clustering.**

        ### 5. Principal Component Analysis (PCA) 2D Projection
        Computes the empirical covariance matrix $\Sigma = \frac{1}{N-1} X_{\text{scaled}}^T X_{\text{scaled}}$, executes spectral eigendecomposition $\Sigma v_k = \lambda_k v_k$, and projects continuous flow coordinates onto the top two eigenvectors ($v_1, v_2$) to visualize multidimensional network clustering in 2D Euclidean space.
        """)

    # -------------------------------------------------------------------------
    # 1. CLUSTERING CONFIGURATION & CONTROLS
    # -------------------------------------------------------------------------
    st.subheader("1. ⚙️ Clustering Hyperparameter & Feature Configuration")
    st.markdown("""
    Configure the K-Means clustering algorithm on actual CyberShield network flow attributes. 
    Select the feature subset, number of clusters ($k$), and feature scaling strategy.
    """)

    cfg_col1, cfg_col2, cfg_col3 = st.columns([2, 1, 1])
    
    with cfg_col1:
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
        # Ensure default features are present in available features
        valid_defaults = [f for f in default_feats if f in available_features]
        selected_features = st.multiselect(
            "Select Telemetry Features for Clustering",
            options=available_features,
            default=valid_defaults,
            help="Choose the continuous and protocol flag attributes used to construct the geometric feature space."
        )

    with cfg_col2:
        k_clusters = st.slider(
            "Number of Clusters (k)",
            min_value=2,
            max_value=8,
            value=3,
            step=1,
            help="Defines the number of centroids to fit in the feature space."
        )

    with cfg_col3:
        scaler_choice = st.selectbox(
            "Feature Normalization",
            options=["RobustScaler", "StandardScaler"],
            index=0,
            help="RobustScaler is strictly recommended for network traffic due to extreme IQR outliers in volumetric DDoS floods."
        )

    if not selected_features or len(selected_features) < 2:
        st.warning("⚠️ Please select at least two features to execute clustering and 2D visualization.")
        return

    # Execute clustering with caching
    with st.spinner("Executing K-Means clustering on CyberShield network traffic..."):
        res = cached_clustering_run(
            features=tuple(selected_features),
            n_clusters=k_clusters,
            scaler_type=scaler_choice,
            random_state=42
        )

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 2. EVALUATION METRICS & CLUSTER SIZES
    # -------------------------------------------------------------------------
    st.subheader("2. 📊 Unsupervised Clustering Performance Evaluation Metrics")
    st.markdown("""
    Unsupervised clustering cannot be evaluated using traditional supervised accuracy. Instead, we compute 
    rigorous intrinsic geometric metrics measuring **cluster compactness** (within-cluster dispersion) and 
    **cluster separation** (between-cluster distance):
    """)

    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        sil_val = res["silhouette_score"]
        sil_desc = "Good Separation" if sil_val > 0.3 else ("Moderate" if sil_val > 0.1 else "Subtle Boundaries")
        st.metric("Silhouette Score", f"{sil_val:.4f}", sil_desc)
    with m_col2:
        db_val = res["davies_bouldin_index"]
        st.metric("Davies-Bouldin Index", f"{db_val:.4f}", "Lower is Better")
    with m_col3:
        ch_val = res["calinski_harabasz_score"]
        st.metric("Calinski-Harabasz", f"{ch_val:,.1f}", "Higher is Better")
    with m_col4:
        st.metric("Inertia (WSS)", f"{res['inertia']:,.1f}", "Sum of Squared Errors")

    st.markdown("""
    > [!NOTE]
    > **Mathematical Metric Interpretations:**
    > - **Silhouette Score ($S \\in [-1, 1]$):** Measures how similar an object is to its own cluster compared to other clusters. Higher values indicate tight, well-separated clusters.
    > - **Davies-Bouldin Index ($DB \\ge 0$):** Ratio of within-cluster scatter to between-cluster separation. Lower scores indicate superior clustering quality.
    > - **Calinski-Harabasz Index (Variance Ratio):** Ratio of between-cluster dispersion to within-cluster dispersion.
    """)

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 3. PCA 2D VISUALIZATION & CLUSTER SIZES
    # -------------------------------------------------------------------------
    st.subheader("3. 🗺️ PCA 2D Cluster Projection & Geometric Distribution")
    
    viz_col1, viz_col2 = st.columns([1.3, 1])
    
    with viz_col1:
        # Plot PCA projection
        fig_pca = plot_pca_clusters(
            pca_coords=res["pca_coords"],
            labels=res["cluster_labels"],
            pca_centroids=res["pca_centroids"],
            explained_var=res["pca_explained_variance"]
        )
        st.pyplot(fig_pca)
        st.caption(f"Principal Components capture {sum(res['pca_explained_variance']):.1f}% of total feature variance across the {len(selected_features)} selected dimensions.")

    with viz_col2:
        st.markdown("#### Cluster Population Breakdown")
        size_data = []
        for c_id, count in res["cluster_sizes"].items():
            pct = res["cluster_percentages"][c_id]
            size_data.append({
                "Cluster": f"Cluster {c_id}",
                "Flow Count": count,
                "Share of Traffic": f"{pct:.2f}%"
            })
        st.dataframe(pd.DataFrame(size_data), use_container_width=True, hide_index=True)

        # Bar chart of cluster sizes
        fig_size, ax_size = plt.subplots(figsize=(5, 3.2), facecolor="#0b0e14")
        ax_size.set_facecolor("#161b22")
        palette = ["#58a6ff", "#3fb950", "#d29922", "#f85149", "#bc8cff", "#f0883e"]
        clusters = [f"C{c}" for c in res["cluster_sizes"].keys()]
        counts = list(res["cluster_sizes"].values())
        
        bars = ax_size.bar(clusters, counts, color=palette[:len(clusters)], edgecolor="#30363d", width=0.55)
        for bar in bars:
            yval = bar.get_height()
            ax_size.text(bar.get_x() + bar.get_width()/2.0, yval + 5, f"{int(yval)}", ha="center", va="bottom", color="#c9d1d9", fontsize=9, fontweight="bold")
        
        style_dark_axis(ax_size, title="Cluster Size Distribution", xlabel="Cluster Cohort", ylabel="Flow Count")
        fig_size.tight_layout()
        st.pyplot(fig_size)

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 4. CLUSTER CENTROIDS & TRAFFIC CHARACTERIZATION
    # -------------------------------------------------------------------------
    st.subheader("4. 🧬 Cluster Centroids & Domain Behavioral Characteristics")
    st.markdown("""
    The table below presents the mathematical centroid coordinates mapped back to the **original, unscaled feature space**. 
    Examining these values reveals the distinct telemetric signature discovered by each cluster:
    """)

    st.dataframe(res["centroids_original_space"].round(2), use_container_width=True)

    # Dynamic behavioral analysis grounded in actual centroid values
    st.markdown("#### 🔬 Automated Behavioral Profile Interpretation:")
    centroids = res["centroids_original_space"]
    
    for c_idx in range(res["n_clusters"]):
        row = centroids.iloc[c_idx]
        pkt_rate = row.get("Flow Packets/s", 0)
        syn_count = row.get("SYN Flag Count", 0)
        ack_count = row.get("ACK Flag Count", 0)
        dur = row.get("Flow Duration", 0)
        fwd_pkts = row.get("Total Fwd Packets", 0)

        # Categorize profile
        if syn_count > 100 or pkt_rate > 500:
            profile_type = "High-Rate Volumetric Flood / SYN Flood"
            color_theme = "threat-card-crit"
            analysis = (
                f"Exhibits extreme packet transmission rates ({pkt_rate:,.1f} pkts/s) and heavy SYN flag presence ({syn_count:,.0f}). "
                "Matches volumetric DDoS and TCP SYN flood attack patterns designed to saturate socket buffers."
            )
        elif syn_count > 10 and ack_count < 10:
            profile_type = "Stealth Reconnaissance / Port Scan Sweeping"
            color_theme = "threat-card-med"
            analysis = (
                f"Elevated SYN count ({syn_count:,.0f}) with near-zero ACK confirmations ({ack_count:,.0f}). "
                "Characteristic of horizontal/vertical TCP port scans probing open services."
            )
        elif dur > 1000 and fwd_pkts > 10:
            profile_type = "Sustained Interactive Session / Normal Benign Communication"
            color_theme = "threat-card-low"
            analysis = (
                f"Balanced handshake with healthy ACK confirmation ({ack_count:,.0f} ACKs) and moderate duration ({dur:,.0f} μs). "
                "Consistent with legitimate enterprise web sessions, database queries, and internal API traffic."
            )
        else:
            profile_type = "Transient Background Network Flow"
            color_theme = "threat-card-low"
            analysis = (
                f"Low packet count ({fwd_pkts:.1f} packets) and low duration ({dur:,.0f} μs). "
                "Corresponds to standard DNS lookups, ICMP keepalives, and nominal transient flows."
            )

        st.markdown(f"""
        <div class="{color_theme}">
            <h5 style="margin:0 0 4px 0;">Cluster {c_idx}: {profile_type}</h5>
            <p style="margin:0; font-size:0.88rem; color:#c9d1d9;">{analysis}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 5. CLUSTER VS. GROUND TRUTH ALIGNMENT ANALYSIS
    # -------------------------------------------------------------------------
    st.subheader("5. 🎯 Cluster vs. Ground Truth Alignment Analysis")
    st.markdown("""
    While K-Means operated strictly **without labels**, we cross-reference the discovered clusters against ground truth 
    labels to evaluate how well unsupervised geometric groupings correspond to known attack classes:
    """)

    align = res["alignment_summary"]
    if align:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Adjusted Rand Index (ARI)", f"{align['adjusted_rand_index']:.4f}", "Chance-Adjusted Alignment")
        with c2:
            st.metric("Normalized Mutual Info (NMI)", f"{align['normalized_mutual_info']:.4f}", "Information Shared")
        with c3:
            st.metric("Overall Cluster Purity", f"{align['cluster_purity'] * 100:.2f}%", "Dominant Class Majority")

        st.markdown("#### Contingency Matrix (Cluster vs. Ground Truth Label)")
        st.dataframe(align["contingency_matrix"], use_container_width=True)

        st.markdown("""
        > [!IMPORTANT]
        > **Academic Note on Clustering Evaluation:**
        > Clustering is an unsupervised technique. We do **not** report clustering accuracy as a supervised metric. 
        > Instead, Adjusted Rand Index (ARI) and Normalized Mutual Information (NMI) quantify the structural overlap between 
        > unsupervised geometric clusters and the human-labeled attack taxonomy. High purity confirms that the feature space captures real attack mechanics.
        """)

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 6. INERTIA / ELBOW ANALYSIS FOR OPTIMAL K SELECTION
    # -------------------------------------------------------------------------
    st.subheader("6. 📈 Inertia & Silhouette Elbow Analysis (k = 2 to 8)")
    st.markdown("""
    To determine the mathematically optimal number of clusters, we compute **Within-Cluster Sum of Squares (Inertia)** 
    and **Silhouette Scores** across $k \\in [2, 8]$:
    """)

    with st.spinner("Computing Elbow curve across k=2 to 8..."):
        elbow_df = cached_elbow_curve(tuple(selected_features), scaler_choice)

    col_elb1, col_elb2 = st.columns([1.2, 1])
    
    with col_elb1:
        # Dual-Axis Elbow Plot
        fig_elb, ax1 = plt.subplots(figsize=(7, 4.2), facecolor="#0b0e14")
        ax1.set_facecolor("#161b22")
        
        color_wcss = "#f85149"
        ax1.set_xlabel("Number of Clusters (k)", color="#c9d1d9", fontsize=10)
        ax1.set_ylabel("Inertia (Within-Cluster Sum of Squares)", color=color_wcss, fontsize=10)
        l1 = ax1.plot(elbow_df["k"], elbow_df["Inertia"], marker="o", color=color_wcss, linewidth=2, label="Inertia (WCSS)")
        ax1.tick_params(axis="y", labelcolor=color_wcss)
        ax1.tick_params(axis="x", labelcolor="#c9d1d9")
        ax1.grid(True, linestyle="--", alpha=0.2, color="#8b949e")

        # Secondary axis for Silhouette Score
        ax2 = ax1.twinx()
        color_sil = "#58a6ff"
        ax2.set_ylabel("Mean Silhouette Score", color=color_sil, fontsize=10)
        l2 = ax2.plot(elbow_df["k"], elbow_df["Silhouette Score"], marker="s", color=color_sil, linewidth=2, linestyle="--", label="Silhouette Score")
        ax2.tick_params(axis="y", labelcolor=color_sil)

        lines = l1 + l2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", loc="center right", fontsize=9)
        
        ax1.set_title("Elbow Method & Silhouette Score vs. Number of Clusters (k)", color="#58a6ff", fontsize=11, fontweight="bold", pad=10)
        fig_elb.tight_layout()
        st.pyplot(fig_elb)

    with col_elb2:
        st.markdown("#### Elbow Optimization Table")
        st.dataframe(elbow_df, use_container_width=True, hide_index=True)
        
        best_sil_row = elbow_df.loc[elbow_df["Silhouette Score"].idxmax()]
        st.success(f"💡 **Optimal k Finding:** Maximum Silhouette score of `{best_sil_row['Silhouette Score']:.4f}` is achieved at **k = {int(best_sil_row['k'])}**, corroborating natural separation between benign baseline traffic and volumetric attack bursts.")

    st.markdown("---")

    # -------------------------------------------------------------------------
    # 7. CYBERSHIELD SOC OPERATIONAL ROLE
    # -------------------------------------------------------------------------
    st.subheader("7. 🛡️ Operational Purpose of Clustering in CyberShield SOC")
    st.markdown("""
    In an enterprise SOC triage workflow, **clustering fulfills three critical defensive roles** that supervised models cannot:
    1. **Zero-Day Telemetry Triage:** When an adversary employs an unobserved evasion technique, supervised classifiers will misclassify the flow as benign or produce low-confidence alerts. K-Means isolates such vectors into distinct out-of-distribution clusters.
    2. **Alert Reduction & Incident Grouping:** SOC analysts cannot review 50,000 isolated alerts per day. Clustering groups thousands of raw network alerts with similar packet and rate profiles into a single triage incident.
    3. **Automated Baseline Verification:** Identifies shifts in benign operational behavior (e.g. software updates or cloud migrations) without requiring model retraining.
    """)

    st.success("✅ **Component 2 Complete:** K-Means clustering, PCA 2D visualization, centroid profiling, unsupervised metrics, elbow analysis, and label alignment verified.")

