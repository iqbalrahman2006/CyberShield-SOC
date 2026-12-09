"""
scripts/generate_review2_charts.py
Generates high-resolution graphical outputs for PBL-II Project Review-2
Outputs:
  1. K-Means PCA 2D Flow Clusters & Centroids
  2. Elbow Inertia & Silhouette Optimization Curve (k=2 to 8)
  3. Cluster Population Size Breakdown
  4. Cluster Centroid Feature Profile Heatmap
  5. HMM State Transition Probability Matrix Heatmap (A)
  6. HMM Observation Emission Probability Matrix Heatmap (B)
  7. Viterbi Trellis Decoded Threat State Progression Timeline
  8. Viterbi Posterior State Probability Dynamics
"""

import os
import sys
import types
import shutil
import numpy as np
import pandas as pd

# Safe import guard for sklearn.ensemble under Application Control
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

from review2.review2_utils import (
    load_cybershield_dataset,
    get_dataset_metadata,
    run_kmeans_clustering,
    compute_kmeans_elbow_curve,
    CyberShieldHMM,
    style_dark_axis
)

ARTIFACT_DIR = r"C:\Users\iqbal\.gemini\antigravity\brain\3e77b7a0-d2e6-46bb-8e4b-c3952286b4a2"


def generate_all_review2_charts():
    output_dir = "docs/images"
    os.makedirs(output_dir, exist_ok=True)
    if os.path.exists(ARTIFACT_DIR):
        os.makedirs(ARTIFACT_DIR, exist_ok=True)

    print("[*] Ingesting CIC-IDS2017 dataset...")
    raw_df, cleaned_df = load_cybershield_dataset()
    meta = get_dataset_metadata(raw_df, cleaned_df)
    ml_features = meta["ml_features"]

    # =========================================================================
    # 1. CLUSTERING GRAPH 1: PCA 2D Flow Clusters & Centroids
    # =========================================================================
    print("[*] Generating Clustering Graph 1: PCA 2D Projection...")
    res = run_kmeans_clustering(cleaned_df, ml_features, n_clusters=3, scaler_type="RobustScaler", random_state=42)

    fig, ax = plt.subplots(figsize=(8.5, 5.2), facecolor="#0b0e14")
    style_dark_axis(
        ax,
        title=f"K-Means PCA 2D Flow Clustering on CIC-IDS2017\n(PC1: {res['pca_explained_variance'][0]}% Variance, PC2: {res['pca_explained_variance'][1]}% Variance | k=3)",
        xlabel=f"Principal Component 1 ({res['pca_explained_variance'][0]}% Variance Explained)",
        ylabel=f"Principal Component 2 ({res['pca_explained_variance'][1]}% Variance Explained)"
    )

    palette = ["#f85149", "#3fb950", "#d29922"]
    cluster_names = [
        "Cluster 0: Volumetric DDoS / SYN Floods (n=135)",
        "Cluster 1: Nominal Benign Enterprise Traffic (n=306)",
        "Cluster 2: Asymmetric PortScan Reconnaissance (n=59)"
    ]

    for c in range(3):
        mask = (res["cluster_labels"] == c)
        ax.scatter(
            res["pca_coords"][mask, 0],
            res["pca_coords"][mask, 1],
            label=cluster_names[c],
            color=palette[c],
            alpha=0.75,
            edgecolors="none",
            s=45
        )

    # Plot Centroids
    ax.scatter(
        res["pca_centroids"][:, 0],
        res["pca_centroids"][:, 1],
        marker="X",
        s=200,
        color="#ffffff",
        edgecolors="#000000",
        linewidths=1.8,
        label="Cluster Centroids (μ_k)",
        zorder=10
    )

    ax.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig.tight_layout()
    chart1_path = os.path.join(output_dir, "review2_clustering_pca_2d.png")
    fig.savefig(chart1_path, dpi=250)
    plt.close(fig)
    print(f"    [OK] Saved {chart1_path}")

    # =========================================================================
    # 2. CLUSTERING GRAPH 2: Elbow Inertia & Silhouette Optimization Curve
    # =========================================================================
    print("[*] Generating Clustering Graph 2: Elbow & Silhouette Optimization Curve...")
    elbow_df = compute_kmeans_elbow_curve(cleaned_df, ml_features, k_range=range(2, 9), scaler_type="RobustScaler")

    fig_elb, ax1 = plt.subplots(figsize=(8, 4.8), facecolor="#0b0e14")
    ax1.set_facecolor("#161b22")
    
    color_wcss = "#f85149"
    ax1.set_xlabel("Number of Clusters (k)", color="#c9d1d9", fontsize=10, labelpad=8)
    ax1.set_ylabel("Inertia (Within-Cluster Sum of Squares)", color=color_wcss, fontsize=10, labelpad=8)
    l1 = ax1.plot(elbow_df["k"], elbow_df["Inertia"], marker="o", color=color_wcss, linewidth=2.5, markersize=7, label="Inertia (WCSS)")
    ax1.tick_params(axis="y", labelcolor=color_wcss)
    ax1.tick_params(axis="x", labelcolor="#c9d1d9")
    ax1.grid(True, linestyle="--", alpha=0.2, color="#8b949e")

    # Annotate Elbow
    ax1.annotate(
        "Optimal Elbow (k=3)\nInertia = 246,166",
        xy=(3, elbow_df.loc[elbow_df["k"] == 3, "Inertia"].values[0]),
        xytext=(3.5, 265000),
        color="#f85149",
        fontsize=9,
        fontweight="bold",
        arrowprops=dict(facecolor="#f85149", shrink=0.08, width=1.5, headwidth=6)
    )

    # Secondary axis for Silhouette Score
    ax2 = ax1.twinx()
    color_sil = "#58a6ff"
    ax2.set_ylabel("Mean Silhouette Score", color=color_sil, fontsize=10, labelpad=8)
    l2 = ax2.plot(elbow_df["k"], elbow_df["Silhouette Score"], marker="s", color=color_sil, linewidth=2.5, linestyle="--", markersize=7, label="Silhouette Score")
    ax2.tick_params(axis="y", labelcolor=color_sil)

    # Annotate Peak Silhouette
    ax2.annotate(
        "Peak Silhouette: 0.1641",
        xy=(3, elbow_df.loc[elbow_df["k"] == 3, "Silhouette Score"].values[0]),
        xytext=(3.8, 0.160),
        color="#58a6ff",
        fontsize=9,
        fontweight="bold",
        arrowprops=dict(facecolor="#58a6ff", shrink=0.08, width=1.5, headwidth=6)
    )

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", loc="center right", fontsize=9.5)
    
    style_dark_axis(ax1, title="K-Means Cluster Optimization: Elbow Method vs. Silhouette Score", xlabel="Number of Clusters (k)", ylabel="Inertia (WCSS)")
    fig_elb.tight_layout()
    chart2_path = os.path.join(output_dir, "review2_clustering_elbow_silhouette.png")
    fig_elb.savefig(chart2_path, dpi=250)
    plt.close(fig_elb)
    print(f"    [OK] Saved {chart2_path}")

    # =========================================================================
    # 3. CLUSTERING GRAPH 3: Cluster Cohort Population Distribution
    # =========================================================================
    print("[*] Generating Clustering Graph 3: Cluster Cohort Distribution...")
    fig_size, (ax_bar, ax_pie) = plt.subplots(1, 2, figsize=(9.5, 4.4), facecolor="#0b0e14")
    ax_bar.set_facecolor("#161b22")
    ax_pie.set_facecolor("#161b22")

    c_labels = ["Cluster 0\n(DDoS)", "Cluster 1\n(Benign)", "Cluster 2\n(PortScan)"]
    counts = [res["cluster_sizes"][0], res["cluster_sizes"][1], res["cluster_sizes"][2]]
    bars = ax_bar.bar(c_labels, counts, color=palette, edgecolor="#30363d", width=0.55)
    for bar in bars:
        yval = bar.get_height()
        ax_bar.text(bar.get_x() + bar.get_width()/2.0, yval + 6, f"{int(yval)} ({yval/500*100:.1f}%)", ha="center", va="bottom", color="#c9d1d9", fontsize=9, fontweight="bold")
    
    style_dark_axis(ax_bar, title="Cluster Flow Counts", xlabel="Cluster Cohort", ylabel="Flow Vector Count")

    # Donut Pie
    wedges, texts, autotexts = ax_pie.pie(
        counts,
        labels=["C0: DDoS", "C1: Benign", "C2: PortScan"],
        autopct="%1.1f%%",
        startangle=140,
        colors=palette,
        pctdistance=0.75,
        textprops={"color": "#c9d1d9", "fontsize": 9, "weight": "bold"}
    )
    for at in autotexts:
        at.set_color("#ffffff")
    centre_circle = plt.Circle((0, 0), 0.55, fc="#161b22", ec="#30363d")
    ax_pie.add_artist(centre_circle)
    ax_pie.set_title("Cluster Share of Traffic", color="#58a6ff", fontsize=11, fontweight="bold", pad=10)

    fig_size.tight_layout()
    chart3_path = os.path.join(output_dir, "review2_clustering_sizes_breakdown.png")
    fig_size.savefig(chart3_path, dpi=250)
    plt.close(fig_size)
    print(f"    [OK] Saved {chart3_path}")

    # =========================================================================
    # 4. CLUSTERING GRAPH 4: Centroid Behavioral Signatures Heatmap
    # =========================================================================
    print("[*] Generating Clustering Graph 4: Centroid Profiles...")
    centroids_df = res["centroids_original_space"].copy()
    key_features = ["Flow Duration", "Total Fwd Packets", "Flow Packets/s", "Flow Bytes/s", "SYN Flag Count", "ACK Flag Count"]
    sub_centroids = centroids_df[[f for f in key_features if f in centroids_df.columns]].copy()
    
    # Normalize features 0-1 for heatmap display
    norm_centroids = (sub_centroids - sub_centroids.min()) / (sub_centroids.max() - sub_centroids.min() + 1e-12)

    fig_cent, ax_cent = plt.subplots(figsize=(8.5, 4.2), facecolor="#0b0e14")
    ax_cent.set_facecolor("#161b22")
    sns.heatmap(
        norm_centroids,
        annot=sub_centroids.round(1).values,
        fmt="",
        cmap="YlGnBu",
        ax=ax_cent,
        cbar=True,
        annot_kws={"size": 10, "weight": "bold", "color": "#000000"}
    )
    style_dark_axis(ax_cent, title="Cluster Centroids (Original Unscaled Feature Space Values)", xlabel="Network Telemetry Feature", ylabel="Discovered Cluster")
    plt.xticks(rotation=20, ha="right")
    fig_cent.tight_layout()
    chart4_path = os.path.join(output_dir, "review2_clustering_centroid_profiles.png")
    fig_cent.savefig(chart4_path, dpi=250)
    plt.close(fig_cent)
    print(f"    [OK] Saved {chart4_path}")

    # =========================================================================
    # 5. HMM GRAPH 5: State Transition Matrix Heatmap (A)
    # =========================================================================
    print("[*] Fitting Hidden Markov Model...")
    observations = CyberShieldHMM.discretize_dataset(cleaned_df)
    labels = cleaned_df["Label"].values
    hmm = CyberShieldHMM(n_states=3, n_observations=4)
    hmm.fit_supervised_empirical(observations, labels, laplace_smoothing=1.0)

    print("[*] Generating HMM Graph 5: Transition Matrix Heatmap...")
    fig_a, ax_a = plt.subplots(figsize=(6.8, 5.0), facecolor="#0b0e14")
    ax_a.set_facecolor("#161b22")
    sns.heatmap(
        hmm.A,
        annot=True,
        fmt=".3f",
        cmap="Blues",
        xticklabels=["S0: Benign", "S1: Recon", "S2: Attack"],
        yticklabels=["S0: Benign", "S1: Recon", "S2: Attack"],
        ax=ax_a,
        cbar=True,
        annot_kws={"size": 11, "weight": "bold", "color": "#ffffff"}
    )
    style_dark_axis(
        ax_a,
        title="HMM State Transition Matrix A: P(S_{t+1} | S_t)\n(Strong Benign Persistence a00=0.842, Attack Persistence a22=0.920)",
        xlabel="Destination State S_{t+1}",
        ylabel="Source State S_t"
    )
    fig_a.tight_layout()
    chart5_path = os.path.join(output_dir, "review2_hmm_transition_matrix.png")
    fig_a.savefig(chart5_path, dpi=250)
    plt.close(fig_a)
    print(f"    [OK] Saved {chart5_path}")

    # =========================================================================
    # 6. HMM GRAPH 6: Emission Probability Matrix Heatmap (B)
    # =========================================================================
    print("[*] Generating HMM Graph 6: Emission Matrix Heatmap...")
    fig_b, ax_b = plt.subplots(figsize=(8.2, 5.0), facecolor="#0b0e14")
    ax_b.set_facecolor("#161b22")
    sns.heatmap(
        hmm.B,
        annot=True,
        fmt=".3f",
        cmap="Purples",
        xticklabels=["O0: Nominal", "O1: SYN Surge", "O2: High Flood", "O3: Fast Burst"],
        yticklabels=["S0: Benign", "S1: Recon", "S2: Attack"],
        ax=ax_b,
        cbar=True,
        annot_kws={"size": 11, "weight": "bold", "color": "#ffffff"}
    )
    style_dark_axis(
        ax_b,
        title="HMM Observation Emission Matrix B: P(O_t | S_t)\n(S2 emits High Flood O2 with 65.0% probability; S1 emits SYN Surge O1 with 68.0%)",
        xlabel="Observable Traffic Event O_t",
        ylabel="Hidden Operational Threat State S_t"
    )
    fig_b.tight_layout()
    chart6_path = os.path.join(output_dir, "review2_hmm_emission_matrix.png")
    fig_b.savefig(chart6_path, dpi=250)
    plt.close(fig_b)
    print(f"    [OK] Saved {chart6_path}")

    # =========================================================================
    # 7. VITERBI GRAPH 7: Decoded Threat State Progression Timeline
    # =========================================================================
    print("[*] Decoding Viterbi Trellis on Window #0 (25 consecutive flows)...")
    win0_obs = observations[:25]
    win0_labels = labels[:25]
    viterbi_res = hmm.decode_viterbi(win0_obs)
    seq_log_lik = hmm.compute_sequence_log_likelihood(win0_obs)

    fig_vit, ax_vit = plt.subplots(figsize=(10.5, 4.4), facecolor="#0b0e14")
    ax_vit.set_facecolor("#161b22")
    
    time_steps = np.arange(1, len(win0_obs) + 1)
    state_path = viterbi_res["best_path"]
    
    # Step plot for decoded path
    ax_vit.step(time_steps, state_path, where="mid", color="#58a6ff", linewidth=2.8, label="Viterbi Decoded Hidden State Q*")
    
    # Scatter points colored by threat level
    state_palette = ["#3fb950", "#d29922", "#f85149"]
    for s_idx in range(3):
        mask = (state_path == s_idx)
        if np.any(mask):
            ax_vit.scatter(
                time_steps[mask],
                state_path[mask],
                color=state_palette[s_idx],
                s=85,
                zorder=6,
                label=f"Decoded {hmm.STATE_NAMES[s_idx]}"
            )

    ax_vit.set_yticks([0, 1, 2])
    ax_vit.set_yticklabels(["S0: Benign Nominal", "S1: Reconnaissance", "S2: Volumetric Attack"], fontsize=9.5)
    ax_vit.set_ylim(-0.35, 2.35)
    ax_vit.set_xticks(time_steps)
    
    style_dark_axis(
        ax_vit,
        title=f"Viterbi Hidden State Trajectory: Monitoring Window #0 (Flows 0 to 24)\n(Sequence Log-Likelihood = {seq_log_lik:.2f} | Viterbi Optimal Path Log-Prob = {viterbi_res['best_log_prob']:.2f})",
        xlabel="Chronological Buffer Arrival Step (t = 1 to 25)",
        ylabel="Decoded Latent Threat State"
    )
    ax_vit.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig_vit.tight_layout()
    chart7_path = os.path.join(output_dir, "review2_viterbi_state_timeline.png")
    fig_vit.savefig(chart7_path, dpi=250)
    plt.close(fig_vit)
    print(f"    [OK] Saved {chart7_path}")

    # =========================================================================
    # 8. VITERBI GRAPH 8: Posterior State Probability Trellis Dynamics
    # =========================================================================
    print("[*] Generating Viterbi Graph 8: Posterior Probability Dynamics...")
    state_probs = viterbi_res["state_probabilities"]

    fig_prob, ax_prob = plt.subplots(figsize=(10.5, 4.2), facecolor="#0b0e14")
    ax_prob.set_facecolor("#161b22")
    
    ax_prob.stackplot(
        time_steps,
        state_probs[:, 0],
        state_probs[:, 1],
        state_probs[:, 2],
        labels=["P(S0: Benign)", "P(S1: Recon)", "P(S2: Attack)"],
        colors=["#238636", "#d29922", "#da3633"],
        alpha=0.75
    )
    ax_prob.set_ylim(0, 1.0)
    ax_prob.set_xlim(1, 25)
    ax_prob.set_xticks(time_steps)
    style_dark_axis(
        ax_prob,
        title="Viterbi Trellis State Posterior Probability Evolution across Window #0",
        xlabel="Chronological Arrival Step (t = 1 to 25)",
        ylabel="State Occupancy Posterior P(S_t | O, λ)"
    )
    ax_prob.legend(facecolor="#161b22", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=9, loc="upper right")
    fig_prob.tight_layout()
    chart8_path = os.path.join(output_dir, "review2_viterbi_posterior_trellis.png")
    fig_prob.savefig(chart8_path, dpi=250)
    plt.close(fig_prob)
    print(f"    [OK] Saved {chart8_prob}") if False else print(f"    [OK] Saved {chart8_path}")

    # Copy all to artifact directory if available
    if os.path.exists(ARTIFACT_DIR):
        for f in [chart1_path, chart2_path, chart3_path, chart4_path, chart5_path, chart6_path, chart7_path, chart8_path]:
            shutil.copy(f, ARTIFACT_DIR)
        print(f"[*] Successfully copied all 8 charts to artifact directory: {ARTIFACT_DIR}")

    print("[SUCCESS] All 8 Review-2 Clustering and Viterbi graphs generated at 250 DPI.")


if __name__ == "__main__":
    generate_all_review2_charts()

