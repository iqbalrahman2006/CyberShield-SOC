# CyberShield: Reproducibility Protocol & Artifact Versioning

**Document**: `docs/27_REPRODUCIBILITY.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Deterministic Execution Standards

[DESIGN DECISION]  
Every stage of CyberShield execution is deterministic and audited:
- **Seed Synchronization**: `seed = 42` is passed explicitly to all random state parameters.
- **Environment Freeze**: All Python package versions are pinned in `requirements.txt` (`scikit-learn==1.4.1.post1`, `lightgbm==4.3.0`, `xgboost==2.0.3`, `shap==0.45.0`, `streamlit==1.32.2`, `pydantic==2.6.4`, `pytest==8.1.1`).
- **Data Hashing**: SHA-256 signatures of all input datasets and output `.joblib` model binaries are recorded in `artifacts/metadata.json`.
- **Command Reproduction**: Complete multi-dataset training, evaluation, and experiment runs can be triggered with a single command:
  ```bash
  python main.py --mode all --seed 42
  ```
