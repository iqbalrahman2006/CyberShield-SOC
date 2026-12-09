# CyberShield: Centralized Configuration Specification

**Document**: `docs/22_CONFIGURATION.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Configuration Philosophy

[DESIGN DECISION]  
All system parameters, dataset paths, train/val/test split ratios, random seeds, model hyperparameter dictionaries, calibration methods, and conflict thresholds are fully externalized into structured YAML configuration files located in `configs/`.

### Key Config Files:
1. `configs/config.yaml`: Global execution flags, logging verbosity, seed (`42`), artifact paths.
2. `configs/datasets.yaml`: Exact file paths, URLs, target column names, and dropped identifier lists for all 8 datasets.
3. `configs/models.yaml`: Hyperparameters for Random Forest, LightGBM, XGBoost, and Logistic Regression per specialist.
4. `configs/routing.yaml`: Schema signatures, required keys, and mapping of domains to model committee IDs.
