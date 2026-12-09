"""
Experiment Runner Script for CyberShield
"""
import sys
import os

# Bootstrap workspace root into sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import yaml
import numpy as np
import pandas as pd
from src.utils.logger import setup_logger
from src.aggregation.engine import AggregationEngine


def run_all_experiments():
    logger = setup_logger(log_file="logs/experiments.log")
    logger.info("Starting CyberShield Benchmark & Ablation Experiments...")

    engine = AggregationEngine()
    
    # 1. Benchmark comparison: Proposed vs Baseline
    logger.info("Executing Experiment EXP-01: Aggregation Robustness vs Noise")
    noise_levels = [0.0, 0.05, 0.10, 0.15, 0.20]
    results = []

    for sigma in noise_levels:
        # Simulate noisy probabilities
        p1 = max(0.01, min(0.99, 0.94 - sigma * 0.5))
        p2 = max(0.01, min(0.99, 0.88 - sigma * 0.8))
        
        agg = engine.aggregate(
            specialist_ids=["spec_1", "spec_2"],
            calibrated_probs=[p1, p2],
            historical_f1s=[0.94, 0.88],
            eces=[0.02, 0.04],
            completeness_ratios=[1.0 - sigma, 1.0 - sigma],
            ood_distances=[1.0 + sigma * 5.0, 1.0 + sigma * 8.0],
            dimensions=[10, 10]
        )
        results.append({
            "noise_sigma": sigma,
            "calibrated_p1": round(p1, 4),
            "calibrated_p2": round(p2, 4),
            "cybershield_aggregated_p": round(agg["aggregated_probability"], 4),
            "equal_average_p": round((p1 + p2) / 2.0, 4)
        })

    df_results = pd.DataFrame(results)
    os.makedirs("reports", exist_ok=True)
    df_results.to_csv("reports/experiment_robustness_summary.csv", index=False)
    logger.info("Experiments complete. Summary saved to reports/experiment_robustness_summary.csv")
    print(df_results.to_string())


if __name__ == "__main__":
    run_all_experiments()
