import os
import json
import matplotlib.pyplot as plt
import numpy as np

def generate_charts():
    os.makedirs("docs/images", exist_ok=True)
    with open("reports/pbl_evaluation_summary.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    plt.style.use("dark_background")

    # 1. Unit 1: Probability Density Function (PDF) & KDE
    pdf_data = data.get("probability_density", {})
    if pdf_data:
        fig, ax = plt.subplots(figsize=(7, 4.5), facecolor="#0b0e14")
        ax.set_facecolor("#161b22")
        x_vals = pdf_data["kde_grid_x"]
        y_vals = pdf_data["kde_density_y"]
        ax.plot(x_vals, y_vals, color="#58a6ff", linewidth=2.5, label="Kernel Density Estimate f(x)")
        ax.fill_between(x_vals, y_vals, color="#58a6ff", alpha=0.25)
        
        # Mean, Median, Mode lines
        ax.axvline(pdf_data["mean"], color="#f85149", linestyle="--", linewidth=1.8, label=f"Mean: {pdf_data['mean']:,.0f}")
        ax.axvline(pdf_data["median"], color="#3fb950", linestyle="-.", linewidth=1.8, label=f"Median: {pdf_data['median']:,.0f}")
        ax.axvline(pdf_data["mode"], color="#d29922", linestyle=":", linewidth=1.8, label=f"Mode: {pdf_data['mode']:,.0f}")
        
        ax.set_title(f"Unit 1: Continuous Probability Density Function (KDE)\nFeature: {pdf_data['feature_name']} (Skewness: {pdf_data['skewness']})", color="#c9d1d9", fontsize=11, fontweight="bold")
        ax.set_xlabel(f"{pdf_data['feature_name']} (μs)", color="#8b949e")
        ax.set_ylabel("Probability Density f(x)", color="#8b949e")
        ax.grid(True, linestyle="--", alpha=0.2, color="#30363d")
        ax.legend(facecolor="#161b22", edgecolor="#30363d", fontsize=9)
        plt.tight_layout()
        plt.savefig("docs/images/pbl_unit1_pdf_kde.png", dpi=200)
        plt.close()
        print("[OK] Generated pbl_unit1_pdf_kde.png")

    # 2. Unit 1: Quantiles & Non-Parametric Dispersion
    q_data = data.get("quantile_analysis", {})
    if q_data:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4.2), facecolor="#0b0e14")
        ax1.set_facecolor("#161b22")
        ax2.set_facecolor("#161b22")
        
        # Percentile bar chart
        ptable = q_data.get("percentiles_table", [])
        p_names = [p["Percentile"].split(" ")[0] for p in ptable]
        p_vals = [p["Value"] for p in ptable]
        bars = ax1.bar(p_names, p_vals, color="#a371f7", edgecolor="#bc8cff", alpha=0.85)
        ax1.set_title("Quantile Threshold Spectrum", color="#c9d1d9", fontsize=10, fontweight="bold")
        ax1.set_ylabel("Value (Flow Duration)", color="#8b949e")
        ax1.tick_params(axis="x", rotation=45, labelsize=8)
        ax1.grid(True, linestyle="--", alpha=0.2, color="#30363d")

        # Boxplot representation
        q1 = q_data["q1"]
        median = q_data["median_q2"]
        q3 = q_data["q3"]
        iqr = q_data["iqr"]
        upper = q_data["upper_bound"]
        ax2.barh([1], [q3 - q1], left=[q1], height=0.4, color="#58a6ff", alpha=0.6, label=f"IQR: {iqr:,.0f}")
        ax2.axvline(median, color="#3fb950", linewidth=2.5, label=f"Median: {median:,.0f}")
        ax2.axvline(upper, color="#f85149", linestyle="--", linewidth=2.0, label=f"1.5×IQR Cutoff: {upper:,.0f}")
        ax2.set_yticks([])
        ax2.set_title(f"Tukey 1.5×IQR Dispersion\n({q_data['outliers_count']} Outliers, {q_data['outliers_percentage']}%)", color="#c9d1d9", fontsize=10, fontweight="bold")
        ax2.set_xlabel("Feature Value Range", color="#8b949e")
        ax2.legend(facecolor="#161b22", edgecolor="#30363d", fontsize=8)
        ax2.grid(True, linestyle="--", alpha=0.2, color="#30363d")

        plt.tight_layout()
        plt.savefig("docs/images/pbl_unit1_quantiles.png", dpi=200)
        plt.close()
        print("[OK] Generated pbl_unit1_quantiles.png")

    # 3. Unit 2: SVM 2D Geometry & Margins
    svm_geo = data.get("svm_2d_geometry", {})
    if svm_geo:
        fig, ax = plt.subplots(figsize=(7, 4.5), facecolor="#0b0e14")
        ax.set_facecolor("#161b22")
        px = np.array(svm_geo["points_x"])
        py = np.array(svm_geo["points_y"])
        lbls = np.array(svm_geo["labels"])

        # Scatter points
        ax.scatter(px[lbls == 1], py[lbls == 1], color="#f85149", label="Attack (+1)", alpha=0.7, edgecolors="none", s=25)
        ax.scatter(px[lbls == 0], py[lbls == 0], color="#3fb950", label="Benign (-1)", alpha=0.7, edgecolors="none", s=25)

        # Support vectors
        sv_x = svm_geo["support_vectors_x"]
        sv_y = svm_geo["support_vectors_y"]
        ax.scatter(sv_x, sv_y, s=80, facecolors="none", edgecolors="#d29922", linewidth=1.8, label=f"Support Vectors (N={len(sv_x)})")

        # Hyperplane and Margins
        xv = np.array(svm_geo["x_vals"])
        ax.plot(xv, svm_geo["decision_boundary_y"], color="#ffffff", linewidth=2.0, label="Hyperplane w^T x + b = 0")
        ax.plot(xv, svm_geo["pos_margin_y"], color="#f85149", linestyle="--", linewidth=1.2, label="Positive Margin (+1)")
        ax.plot(xv, svm_geo["neg_margin_y"], color="#3fb950", linestyle="--", linewidth=1.2, label="Negative Margin (-1)")

        ax.set_title(f"Unit 2: SVM Hyperplane Formulation & Margin Geometry\nMargin Width W = {svm_geo['margin_width']:,.2f}", color="#c9d1d9", fontsize=10, fontweight="bold")
        ax.set_xlabel(svm_geo["feature_x"], color="#8b949e")
        ax.set_ylabel(svm_geo["feature_y"], color="#8b949e")
        ax.grid(True, linestyle="--", alpha=0.2, color="#30363d")
        ax.legend(facecolor="#161b22", edgecolor="#30363d", fontsize=8, loc="upper right")
        plt.tight_layout()
        plt.savefig("docs/images/pbl_unit2_svm_geometry.png", dpi=200)
        plt.close()
        print("[OK] Generated pbl_unit2_svm_geometry.png")

    # 4. EDA: Correlation Heatmap
    eda = data.get("eda_artifacts", {})
    if eda and "correlation_matrix" in eda:
        corr_dict = eda["correlation_matrix"]
        cols = list(corr_dict.keys())
        matrix = np.array([[corr_dict[c1].get(c2, 0.0) for c2 in cols] for c1 in cols])

        fig, ax = plt.subplots(figsize=(7.5, 5.5), facecolor="#0b0e14")
        ax.set_facecolor("#161b22")
        im = ax.imshow(matrix, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(cols)))
        ax.set_yticks(range(len(cols)))
        ax.set_xticklabels([c[:12] for c in cols], rotation=45, ha="right", fontsize=8, color="#c9d1d9")
        ax.set_yticklabels([c[:12] for c in cols], fontsize=8, color="#c9d1d9")
        cbar = fig.colorbar(im, ax=ax, shrink=0.8)
        cbar.ax.tick_params(colors="#8b949e")
        ax.set_title("Exploratory Data Analysis: Feature Correlation Heatmap (Pearson r)", color="#c9d1d9", fontsize=11, fontweight="bold")
        plt.tight_layout()
        plt.savefig("docs/images/pbl_eda_correlation.png", dpi=200)
        plt.close()
        print("[OK] Generated pbl_eda_correlation.png")

    # 5. Comparative Models Performance
    import re
    comp = data.get("comparative_analysis", {})
    if comp and "comparative_table" in comp:
        table = comp["comparative_table"]
        clf_rows = [r for r in table if "Classification" in r.get("Task", "")]
        models = [r["Model Architecture"] for r in clf_rows]
        accs = [float(re.findall(r"\d+\.?\d*", str(r["Test Metric"]))[0]) for r in clf_rows]
        f1s = [float(re.findall(r"\d+\.?\d*", str(r["Macro F1"]))[0]) for r in clf_rows]

        fig, ax = plt.subplots(figsize=(7.5, 4.2), facecolor="#0b0e14")
        ax.set_facecolor("#161b22")
        x = np.arange(len(models))
        width = 0.35
        ax.bar(x - width/2, accs, width, label="Test Accuracy (%)", color="#58a6ff", alpha=0.85)
        ax.bar(x + width/2, f1s, width, label="Macro F1-Score (%)", color="#3fb950", alpha=0.85)
        ax.set_ylabel("Score (%)", color="#8b949e")
        ax.set_title("Comparative Model Performance Matrix (Classification)", color="#c9d1d9", fontsize=11, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(models, color="#c9d1d9", fontsize=8, rotation=15, ha="right")
        ax.set_ylim(0, 110)
        ax.legend(facecolor="#161b22", edgecolor="#30363d", fontsize=9)
        ax.grid(True, linestyle="--", alpha=0.2, color="#30363d")
        plt.tight_layout()
        plt.savefig("docs/images/pbl_comparative_models.png", dpi=200)
        plt.close()
        print("[OK] Generated pbl_comparative_models.png")

if __name__ == "__main__":
    generate_charts()
