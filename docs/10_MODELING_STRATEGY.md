# CyberShield: Modeling Strategy & Model Zoo

**Document**: `docs/10_MODELING_STRATEGY.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Classical ML Baseline & Specialist Model Selection

[DESIGN DECISION]  
In alignment with the student laptop computational constraint and tabular ML best practices, tree-based ensembles and regularized linear models serve as the foundational model candidates across all 8 datasets. Deep neural networks are deliberately avoided as classical gradient-boosted trees consistently achieve superior or equivalent tabular performance with $10\times$ lower training and inference latencies.

### Model Candidate Zoo:
1. **Random Forest Classifier (`RandomForestClassifier`)**:
   - *Strengths*: Robust to noisy non-linear features, low variance, out-of-the-box feature importance.
   - *Default Hyperparameters*: `n_estimators=100`, `max_depth=15`, `min_samples_split=5`, `class_weight='balanced'`, `n_jobs=-1`.
2. **LightGBM / XGBoost (`LGBMClassifier` / `XGBClassifier`)**:
   - *Strengths*: State-of-the-art tabular accuracy, gradient-based handling of complex interactions, native histogram binning for fast training.
   - *Default Hyperparameters*: `learning_rate=0.05`, `n_estimators=150`, `num_leaves=31`, `subsample=0.8`, `colsample_bytree=0.8`.
3. **Extra Trees Classifier (`ExtraTreesClassifier`)**:
   - *Strengths*: Extremely fast randomized splitting, highly effective on high-throughput IoT flood data (BoT-IoT).
4. **Regularized Logistic Regression (`LogisticRegression`)**:
   - *Strengths*: Fast, convex baseline; provides linear benchmark for all complex ensembles.
   - *Default Hyperparameters*: `penalty='l2'`, `C=1.0`, `solver='lbfgs'`, `max_iter=1000`.

---

## 2. Model Selection Protocol per Specialist Domain

```
[For Each Domain Dataset]
1. Train Linear Baseline (Logistic Regression)
2. Train Tree Baseline (Decision Tree / Random Forest)
3. Train Gradient Boosted Ensemble (LightGBM / XGBoost)
4. Evaluate on 5-Fold Stratified Cross-Validation using Macro-F1 and PR-AUC
5. Select Top Specialist Architecture
6. Fit Probability Calibrator on Validation Fold
7. Lock Model Artifacts into Model Registry
```

---

## 3. Specialist Domain Assignments

| Specialist Model ID | Architecture | Assigned Dataset | Target Task | Primary Metric |
| :--- | :--- | :--- | :--- | :--- |
| `spec_net_cic17` | Random Forest / LightGBM | CIC-IDS2017 (`DS-01`) | Binary Attack Detection / Multiclass | Macro-F1 / PR-AUC |
| `spec_net_unsw15` | LightGBM | UNSW-NB15 (`DS-02`) | Binary Attack Detection / 10-Class | Macro-F1 / PR-AUC |
| `spec_net_nslkdd` | Logistic / Decision Tree | NSL-KDD (`DS-03`) | Benchmark Anomaly Detection | Accuracy / Macro-F1 |
| `spec_iot_bot` | ExtraTrees / LightGBM | BoT-IoT (`DS-04`) | IoT Flood / DoS Detection | PR-AUC / Recall |
| `spec_iot_ton` | XGBoost | TON_IoT (`DS-05`) | Multi-Attack IoT Detection | Macro-F1 / ROC-AUC |
| `spec_web_url` | Random Forest | ISCX-URL-2016 (`DS-06`) | 5-Class Malicious URL Detection | Macro-F1 / PR-AUC |
| `spec_web_phish` | LightGBM | UCI Phishing (`DS-07`) | Binary Phishing Detection | Accuracy / ROC-AUC |
| `spec_mem_mal` | Random Forest | CIC-MalMem-2022 (`DS-08`) | Memory Forensic Malware Detection | Macro-F1 / Recall |
