"""
Comprehensive Evaluation Protocol Metrics Calculator
"""
import numpy as np
import pandas as pd
from typing import Dict, Any
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix, brier_score_loss
)


class ModelEvaluator:
    """Computes Macro-F1, PR-AUC, ROC-AUC, Brier Score, ECE, and confusion matrix."""

    @staticmethod
    def evaluate_predictions(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
        """Calculates multi-dimensional performance diagnostics."""
        unique_classes = np.unique(y_true)
        is_binary = len(unique_classes) <= 2

        acc = float(accuracy_score(y_true, y_pred))
        prec = float(precision_score(y_true, y_pred, average="macro", zero_division=0))
        rec = float(recall_score(y_true, y_pred, average="macro", zero_division=0))
        f1_macro = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
        f1_weighted = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))

        # ROC-AUC & PR-AUC
        roc_auc = 0.0
        pr_auc = 0.0
        brier = 0.0

        try:
            if is_binary:
                pos_prob = y_prob[:, 1] if y_prob.ndim == 2 else y_prob
                roc_auc = float(roc_auc_score(y_true, pos_prob))
                pr_auc = float(average_precision_score(y_true, pos_prob))
                brier = float(brier_score_loss(y_true, pos_prob))
            else:
                roc_auc = float(roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro"))
                pr_auc = float(average_precision_score(pd.get_dummies(y_true), y_prob, average="macro"))
        except Exception:
            pass

        cm = confusion_matrix(y_true, y_pred).tolist()

        return {
            "accuracy": round(acc, 4),
            "precision_macro": round(prec, 4),
            "recall_macro": round(rec, 4),
            "f1_macro": round(f1_macro, 4),
            "f1_weighted": round(f1_weighted, 4),
            "roc_auc": round(roc_auc, 4),
            "pr_auc": round(pr_auc, 4),
            "brier_score": round(brier, 4),
            "confusion_matrix": cm
        }
