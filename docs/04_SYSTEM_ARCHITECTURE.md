# CyberShield: Comprehensive System Architecture

**Document**: `docs/04_SYSTEM_ARCHITECTURE.md`  
**Status**: [DESIGN DECISION] Finalized  
**Architecture Pattern**: Modular Layered Pipeline with Domain Routing & Committee Aggregation  

---

## 1. Complete 21-Layer Architectural Decomposition

[DESIGN DECISION]  
CyberShield is architected across 21 discrete conceptual layers to guarantee modularity, separation of concerns, complete testability, and zero cross-modality contamination:

```
[Layer 01] Dataset Registry               -> Formal catalog of datasets, URLs, hashes, licenses, schemas.
[Layer 02] Dataset Acquisition            -> Deterministic downloaders, cache managers, integrity verifiers.
[Layer 03] Dataset Validation             -> Schema assertion, null checks, range verification, type casting.
[Layer 04] Dataset Adapters               -> Object-oriented adapters implementing BaseDatasetAdapter.
[Layer 05] Preprocessing Pipeline         -> Imputation, leak-free scaling, categorical encoding.
[Layer 06] Feature Engineering            -> Identifier dropping, correlation pruning, variance thresholding.
[Layer 07] Model Training                 -> Stratified K-Fold CV, hyperparameter tuning, checkpointing.
[Layer 08] Model Evaluation               -> PR-AUC, ROC-AUC, Macro-F1, Brier Score, ECE computation.
[Layer 09] Model Registry                 -> Versioned serialization of models, scalers, and metadata.
[Layer 10] Inference Engine               -> Single-sample and batch vector inference runners.
[Layer 11] Input Routing Engine           -> Modality classifier, schema inspector, committee dispatcher.
[Layer 12] Prediction Normalization       -> Post-hoc Platt sigmoid scaling & isotonic calibration.
[Layer 13] Reliability Estimation Engine  -> Dynamic weight calculator (F1, ECE, data quality, OOD distance).
[Layer 14] Conflict Detection Engine      -> Pairwise variance & Shannon entropy divergence metrics.
[Layer 15] Aggregation Engine             -> Reliability-weighted Bayesian probability fusion.
[Layer 16] Threat Prioritization Engine   -> Threat Score (0-100) mapping and severity tier assignment.
[Layer 17] Explainability (XAI) Engine    -> TreeSHAP & KernelSHAP local feature attribution extractors.
[Layer 18] Operational Dashboard          -> Multi-page Streamlit SOC interface with interactive scanner.
[Layer 19] Structured Logging & Audit     -> JSON-formatted structured telemetry logger with UUID tracing.
[Layer 20] Automated Testing Suite        -> Pytest unit, integration, leak detection, and smoke tests.
[Layer 21] Experiment Tracking            -> Structured JSON/YAML experiment records with deterministic seeds.
```

---

## 2. End-to-End Operational Pipeline Diagram

```mermaid
graph TD
    subgraph Layer_01_06 ["Data & Feature Layer (Offline / Training)"]
        D_REG[Dataset Registry] --> D_ACQ[Dataset Acquisition]
        D_ACQ --> D_VAL[Dataset Validation]
        D_VAL --> D_ADAPT[Dataset Adapters]
        D_ADAPT --> SPLIT[Strict Train / Val / Test Split]
        SPLIT --> D_PREP[Fit Leak-Free Preprocessor on Train]
        D_PREP --> D_FEAT[Feature Engineering & Selection]
    end

    subgraph Layer_07_09 ["Model Zoo & Calibration Layer"]
        D_FEAT --> M_TRAIN[Stratified K-Fold Training]
        M_TRAIN --> M_CALIB[Validation Set Probability Calibration]
        M_CALIB --> M_EVAL[Comprehensive Metrics Evaluation]
        M_EVAL --> M_REG[Model & Metadata Registry]
    end

    subgraph Layer_10_17 ["Inference, Routing & Aggregation Layer (Online)"]
        INPUT[Raw Telemetry Input Event] --> ROUTER[Input Router & Schema Inspector]
        ROUTER -->|NetFlow Vector| COMM_NET[NetFlow Specialist Committee]
        ROUTER -->|IoT Vector| COMM_IOT[IoT Specialist Committee]
        ROUTER -->|URL Vector| COMM_WEB[Web Specialist Committee]
        ROUTER -->|Memory Vector| COMM_MEM[Memory Specialist Committee]

        M_REG -.->|Load Weights & Calibrators| COMM_NET & COMM_IOT & COMM_WEB & COMM_MEM

        COMM_NET & COMM_IOT & COMM_WEB & COMM_MEM --> CAL_OUT[Calibrated Probabilities]
        CAL_OUT --> REL_CALC[Reliability Weight Calculation]
        CAL_OUT --> CONF_CALC[Conflict & Divergence Detector]
        REL_CALC & CONF_CALC --> AGG_ENG[Reliability-Weighted Aggregator]
        AGG_ENG --> TS_ENG[Threat Scoring & Prioritization]
        TS_ENG --> XAI_ENG[SHAP Feature Attribution Engine]
    end

    subgraph Layer_18_21 ["Presentation, Logging & Governance"]
        XAI_ENG --> OUT_SCHEMA[Standardized CyberShield Model Output Schema]
        OUT_SCHEMA --> STREAMLIT[Streamlit Operations Dashboard]
        OUT_SCHEMA --> AUDIT_LOG[JSON Structured Audit Logs]
        OUT_SCHEMA --> EXP_TRACK[Reproducibility & Experiment Tracker]
    end
```

---

## 3. Component Interface Contracts

Every architectural component adheres to a strict interface contract:

### Component A: `DatasetAdapter`
- **Input**: Raw file paths, split parameters (`train_ratio`, `seed`).
- **Output**: Cleaned, leak-free `(X_train, y_train), (X_val, y_val), (X_test, y_test)`, feature names, class mappings.
- **Contract Methods**: `load()`, `validate()`, `split()`, `fit_transform()`, `transform()`, `get_schema()`.

### Component B: `InputRouter`
- **Input**: Raw dictionary or pandas Series representing an unknown telemetry record.
- **Output**: `TargetDomain` enum (`ENTERPRISE_NETFLOW`, `IOT_SECURITY`, `WEB_PHISHING`, `ENDPOINT_MEMORY`) + validated feature vector.
- **Failure Mode**: Raises `IncompatibleSchemaError` with exact missing/unexpected keys if the input does not match any known domain signature.

### Component C: `ReliabilityEngine`
- **Input**: Calibrated probabilities $\{\hat{p}_i\}$, model metadata, input vector $x$.
- **Output**: Array of non-negative normalized weights $\{w_i\}$ where $\sum w_i = 1.0$.

### Component D: `ConflictDetector`
- **Input**: Calibrated probabilities $\{\hat{p}_i\}$, weights $\{w_i\}$.
- **Output**: Disagreement metrics (variance $\Delta_{\text{var}}$, Shannon entropy $\Delta_{\text{entropy}}$, boolean flag `is_conflicted`).

### Component E: `ThreatScorer`
- **Input**: Aggregated probability $\mathcal{P}^*$, conflict status.
- **Output**: `ThreatScore` ($0-100$), `SeverityTier` (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), `ActionRecommendation`.
