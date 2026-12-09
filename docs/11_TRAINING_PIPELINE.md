# CyberShield: Training Pipeline Specification

**Document**: `docs/11_TRAINING_PIPELINE.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. End-to-End Training Lifecycle Protocol

[DESIGN DECISION]  
Training across all 8 datasets is orchestrated through automated, reproducible CLI scripts (`scripts/train_specialists.py`) maintaining strict deterministic control.

```
                    +-----------------------------+
                    |  1. Configuration Ingestion |
                    |      (configs/models.yaml)  |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 2. Dataset Adapter Loading  |
                    |     (src/data/adapters.py)  |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 3. Stratified K-Fold Split  |
                    |    (K=5, random_state=42)   |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 4. Train Preprocessor Fit   |
                    |     (RobustScaler, OHE)     |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 5. Specialist Model Fit     |
                    |     (LGBM / RF / XGB)       |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 6. Probability Calibration  |
                    |   (Platt Sigmoid on Val)    |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 7. Test Set Evaluation      |
                    |  (Zero Leakage Assessment)  |
                    +--------------+--------------+
                                   |
                                   v
                    +-----------------------------+
                    | 8. Artifact Serialization   |
                    |  (.joblib, metadata.json)   |
                    +-----------------------------+
```

---

## 2. Deterministic Reproducibility Controls

- **Master Random Seed**: Fixed at `42` across NumPy (`np.random.seed(42)`), Scikit-Learn (`random_state=42`), LightGBM (`random_state=42`), and XGBoost (`seed=42`).
- **Data Integrity Verification**: SHA-256 cryptographic hashes are computed and recorded for every input CSV and resulting serialized model artifact in `artifacts/metadata.json`.
- **Artifact Serialization Structure**:
  ```
  models/
  ├── spec_net_cic17/
  │   ├── model.joblib
  │   ├── preprocessor.joblib
  │   ├── calibrator.joblib
  │   └── metadata.json
  ├── spec_net_unsw15/
  ├── spec_net_nslkdd/
  ├── spec_iot_bot/
  ├── spec_iot_ton/
  ├── spec_web_url/
  ├── spec_web_phish/
  └── spec_mem_mal/
  ```
