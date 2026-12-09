"""
Training Pipeline for all 8 CyberShield Specialists
Loads dataset adapters, fits leak-free preprocessors, trains estimators, fits Platt calibrators, and saves serialized artifacts to models/
"""
import sys
import os

# Bootstrap workspace root into sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import yaml
import joblib
import json
import pandas as pd
import numpy as np
from src.utils.logger import setup_logger
from src.data.adapters import (
    CICIDS2017Adapter, UNSWNB15Adapter, NSLKDDAdapter,
    BoTIoTAdapter, TONIoTAdapter, ISCXURLAdapter,
    UCIPhishingAdapter, CICMalMemAdapter
)
from src.models.specialists import create_specialist_model
from src.evaluation.evaluator import ModelEvaluator


ADAPTER_MAP = {
    "DS-01": (CICIDS2017Adapter, "data/raw/cic_ids2017"),
    "DS-02": (UNSWNB15Adapter, "data/raw/unsw_nb15"),
    "DS-03": (NSLKDDAdapter, "data/raw/nsl_kdd/KDDTrain+_sample.csv"),
    "DS-04": (BoTIoTAdapter, "data/raw/bot_iot/bot_iot_sample.csv"),
    "DS-05": (TONIoTAdapter, "data/raw/ton_iot/ton_iot_sample.csv"),
    "DS-06": (ISCXURLAdapter, "data/raw/iscx_url2016/iscx_url2016_sample.csv"),
    "DS-07": (UCIPhishingAdapter, "data/raw/uci_phishing/uci_phishing_sample.csv"),
    "DS-08": (CICMalMemAdapter, "data/raw/cic_malmem2022/cic_malmem2022_sample.csv"),
}


def train_all():
    logger = setup_logger(log_file="logs/train.log")
    logger.info("Starting Multi-Dataset Specialist Training...")

    with open("configs/models.yaml", "r", encoding="utf-8") as f:
        models_cfg = yaml.safe_load(f)["models"]

    os.makedirs("models", exist_ok=True)
    summary_records = []

    for model_id, m_cfg in models_cfg.items():
        ds_id = m_cfg["dataset_id"]
        logger.info(f"--- Training Specialist: {model_id} on {ds_id} ({m_cfg['architecture']}) ---")

        if ds_id not in ADAPTER_MAP:
            logger.warning(f"No adapter registered for {ds_id}, skipping.")
            continue

        adapter_cls, data_path = ADAPTER_MAP[ds_id]
        adapter = adapter_cls()

        if not os.path.exists(data_path):
            logger.warning(f"Data path '{data_path}' does not exist. Run scripts/generate_synthetic_benchmark_data.py first.")
            continue

        # Load and clean
        raw_df = adapter.load_raw(data_path)
        X, y = adapter.clean_and_prepare(raw_df)
        splits = adapter.split(X, y, test_size=0.20, val_size=0.15, seed=42)

        # Instantiate specialist
        specialist = create_specialist_model(
            model_id=model_id,
            dataset_id=ds_id,
            domain=adapter.domain,
            architecture=m_cfg["architecture"],
            params=m_cfg["params"]
        )

        # Fit model + calibrator
        specialist.fit(
            X_train=splits["X_train"],
            y_train=splits["y_train"],
            X_val=splits["X_val"],
            y_val=splits["y_val"]
        )

        # Evaluate on Test Partition
        test_preds, test_probs = specialist.predict_calibrated(splits["X_test"])
        y_test_enc = specialist.preprocessor.transform_target(splits["y_test"])
        eval_metrics = ModelEvaluator.evaluate_predictions(y_test_enc, test_preds, test_probs)
        specialist.historical_f1 = eval_metrics["f1_macro"]

        logger.info(f"Evaluation results for {model_id}: Macro-F1={eval_metrics['f1_macro']}, PR-AUC={eval_metrics['pr_auc']}, Brier={eval_metrics['brier_score']}")

        # Save artifacts
        model_out_dir = os.path.join("models", model_id)
        os.makedirs(model_out_dir, exist_ok=True)
        joblib.dump(specialist, os.path.join(model_out_dir, "specialist.joblib"))

        meta = {
            "model_id": model_id,
            "dataset_id": ds_id,
            "domain": adapter.domain,
            "architecture": m_cfg["architecture"],
            "features_count": len(specialist.preprocessor.transformed_feature_names),
            "metrics": eval_metrics
        }
        with open(os.path.join(model_out_dir, "metadata.json"), "w", encoding="utf-8") as mf:
            json.dump(meta, mf, indent=2)

        summary_records.append(meta)

    # Save global training report
    os.makedirs("reports", exist_ok=True)
    with open("reports/training_summary.json", "w", encoding="utf-8") as sf:
        json.dump(summary_records, sf, indent=2)

    logger.info("Training pipeline completed successfully for all active specialists.")
    print(f"[SUCCESS] Trained and calibrated {len(summary_records)} specialist models.")


if __name__ == "__main__":
    train_all()
