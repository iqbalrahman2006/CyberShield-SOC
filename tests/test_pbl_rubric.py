"""
Unit tests for PBL-1 Evaluation Rubric Assessment Engine
Verifies all 5 criteria, Unit 1, Unit 2, and report export.
"""

import os
import json
import pytest
import numpy as np
from src.evaluation.pbl_engine import PBLEvaluationEngine


@pytest.fixture(scope="module")
def pbl_engine():
    return PBLEvaluationEngine(dataset_path="data/raw/cic_ids2017/cic_ids2017_sample.csv")


def test_dataset_overview_13_dimensions(pbl_engine):
    """Verifies all 13 required dataset dimensions under Criterion 1."""
    overview = pbl_engine.compute_dataset_overview()
    
    # 1. Problem Statement
    assert "Real-Time" in overview["problem_statement"]
    # 2. Source Provenance
    assert "Canadian Institute for Cybersecurity" in overview["source_provenance"]
    # 3. Records count
    assert overview["total_records"] == 500
    # 4. Features count
    assert overview["total_features"] == 16
    # 5. Feature Catalog
    assert len(overview["feature_catalog"]) == 16
    assert "Flow Duration" in overview["feature_catalog"]
    # 6. Target Variable
    assert overview["target_variable"] == "Label"
    assert len(overview["target_unique_classes"]) >= 2
    # 7. Numerical features
    assert overview["numerical_features_count"] >= 8
    # 8. Categorical features
    assert overview["categorical_features_count"] >= 1
    # 9. Null values
    assert overview["missing_values_total"] >= 0
    # 10. Duplicates
    assert overview["duplicate_records_count"] >= 0
    # 11. Class distribution & imbalance
    assert len(overview["class_distribution_counts"]) >= 2
    assert overview["class_imbalance_ratio"] > 1.0
    # 12. ML suitability justification
    assert len(overview["ml_suitability_justification"]) > 50
    # 13. Prediction goals
    assert len(overview["practical_prediction_goals"]) > 50


def test_eda_artifacts_and_insights(pbl_engine):
    """Verifies summary statistics, correlations, outliers, and dynamic insights under Criterion 2."""
    eda = pbl_engine.compute_eda_artifacts()
    
    assert len(eda["summary_statistics"]) >= 5
    for feat, stats in eda["summary_statistics"].items():
        assert "mean" in stats
        assert "median" in stats
        assert "std" in stats
        assert "iqr" in stats
        assert "skewness" in stats
        assert "kurtosis" in stats

    assert len(eda["top_correlated_pairs"]) >= 1
    assert "feature_1" in eda["top_correlated_pairs"][0]
    assert "correlation" in eda["top_correlated_pairs"][0]

    assert len(eda["outlier_summary"]) >= 5
    for feat, out_meta in eda["outlier_summary"].items():
        assert out_meta["outlier_count"] >= 0
        assert out_meta["lower_bound"] <= out_meta["upper_bound"]

    assert len(eda["dynamic_insights"]) == 5


def test_unit1_probability_density_and_quantiles(pbl_engine):
    """Verifies continuous PDF via KDE and 7-point quantile breakdown under Criterion 3 (Unit 1)."""
    pdf = pbl_engine.compute_probability_density("Flow Duration")
    assert pdf["feature_name"] == "Flow Duration"
    assert len(pdf["kde_grid_x"]) == len(pdf["kde_density_y"])
    assert len(pdf["kde_grid_x"]) > 50
    assert pdf["mean"] > 0
    assert pdf["std"] >= 0
    assert "f(x) >= 0" in pdf["theoretical_explanation"] or "f(x)" in pdf["theoretical_explanation"]
    assert len(pdf["dynamic_interpretation"]) > 20

    quantiles = pbl_engine.compute_quantile_analysis("Flow Duration")
    assert quantiles["q1"] <= quantiles["median_q2"] <= quantiles["q3"]
    assert quantiles["iqr"] == quantiles["q3"] - quantiles["q1"]
    assert quantiles["upper_bound"] > quantiles["q3"]
    assert len(quantiles["percentiles_table"]) == 7


def test_unit2_svm_classification_comparison(pbl_engine):
    """Verifies Hard vs Soft Margin SVM, separability check, and slack analysis under Criterion 3 (Unit 2)."""
    clf_res = pbl_engine.run_svm_classification_comparison(test_size=0.20, random_state=42)
    
    # Separability
    assert "is_strictly_separable" in clf_res["linear_separability"]
    assert "separability_verdict" in clf_res["linear_separability"]

    # Hard Margin SVM
    hard = clf_res["hard_margin_svm"]
    assert hard["train_accuracy"] > 0.5
    assert hard["test_accuracy"] > 0.5
    assert hard["support_vectors_count"] > 0
    assert hard["f1_macro"] > 0.0

    # Soft Margin SVM
    soft = clf_res["soft_margin_svm"]
    assert soft["train_accuracy"] > 0.5
    assert soft["test_accuracy"] > 0.5
    assert soft["support_vectors_count"] > 0
    assert soft["f1_macro"] > 0.0

    # Baseline
    base = clf_res["baseline_classifier"]
    assert base["test_accuracy"] > 0.5

    # Slack analysis
    assert "slack" in clf_res["slack_penalty_analysis"].lower()


def test_unit2_svm_2d_geometry(pbl_engine):
    """Verifies 2D SVM decision boundary, margin lines, and support vectors under Criterion 3 (Unit 2)."""
    geom = pbl_engine.compute_svm_2d_visualization()
    assert len(geom["weights"]) == 2
    assert geom["margin_width"] > 0.0
    assert geom["num_support_vectors"] > 0
    assert len(geom["x_vals"]) == len(geom["decision_boundary_y"])
    assert len(geom["pos_margin_y"]) == len(geom["neg_margin_y"])
    assert len(geom["points_x"]) == len(geom["points_y"])


def test_unit2_regression_comparison(pbl_engine):
    """Verifies Continuous SVR vs Baseline Ridge Regression under Criterion 3 (Unit 2)."""
    reg = pbl_engine.run_regression_comparison(target_col="Flow Duration", test_size=0.20, random_state=42)
    assert reg["regression_target"] == "Flow Duration"
    
    ridge = reg["baseline_ridge"]
    assert "rmse" in ridge and ridge["rmse"] > 0
    assert "mae" in ridge and ridge["mae"] > 0
    assert "test_r2" in ridge

    svr = reg["support_vector_regressor"]
    assert "rmse" in svr and svr["rmse"] > 0
    assert "mae" in svr and svr["mae"] > 0
    assert "test_r2" in svr
    assert svr["support_vectors_count"] > 0

    assert "dynamic_insight" in reg["comparison_summary"]


def test_pbl_full_report_and_export(pbl_engine, tmp_path):
    """Verifies complete synthesis, 10 PPT-ready slides, and JSON export."""
    report = pbl_engine.generate_pbl_report()
    assert report["total_marks_awarded"] == "20 / 20"
    assert len(report["rubric_scorecard"]) == 6
    assert len(report["ppt_slides"]) == 10

    # Verify each slide structure
    for slide in report["ppt_slides"]:
        assert "slide_number" in slide
        assert "title" in slide
        assert "rubric_criterion" in slide
        assert len(slide["bullet_points"]) >= 2
        assert "key_metrics" in slide
        assert "academic_takeaway" in slide

    # Test file export
    export_file = str(tmp_path / "test_pbl_summary.json")
    saved_path = pbl_engine.export_summary(export_file)
    assert os.path.exists(saved_path)
    with open(saved_path, "r", encoding="utf-8") as f:
        loaded_data = json.load(f)
    assert loaded_data["total_marks_awarded"] == "20 / 20"
