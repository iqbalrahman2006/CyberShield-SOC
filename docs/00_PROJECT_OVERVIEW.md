# CyberShield: Project Overview

**Document**: `docs/00_PROJECT_OVERVIEW.md`  
**Status**: [DESIGN DECISION] Finalized  
**Framework Version**: 1.0.0-PROD  

---

## 1. Executive Summary

[DESIGN DECISION]  
**CyberShield** is an advanced, multi-dataset machine learning framework designed for intelligent cyber threat assessment, prioritization, and alert triage. Rather than forcing heterogeneous cybersecurity telemetry into an artificial single-model voter or a naive monolithic feature space, CyberShield introduces an **Input Router & Domain Committee Architecture** coupled with a **Reliability-Aware Multi-Model Aggregation Engine**.

[VERIFIED FACT]  
Cybersecurity operations centers (SOCs) face overwhelming alert fatigue (often exceeding 10,000 alerts daily per tier-1 analyst team), high false-positive rates, and uncalibrated machine learning outputs. CyberShield directly tackles this challenge by:
1. Routing raw events to domain-specific specialist model committees (Enterprise Network Flow, IoT Security, Web/Phishing URLs, and Endpoint Memory Forensics).
2. Quantifying model reliability using historical validation performance ($F1_{\text{macro}}$), probability calibration error (Expected Calibration Error - ECE), input data completeness, and out-of-distribution (OOD) Mahalanobis distance.
3. Detecting pairwise probability divergence and Shannon entropy conflict among committee specialists.
4. Synthesizing an interpretable **Threat Score ($TS \in [0, 100]$)** with SHAP-based feature attributions.

---

## 2. System Architecture Blueprint

```mermaid
graph TB
    subgraph Ingestion ["1. Telemetry Ingestion & Routing"]
        E[Incoming Telemetry Event] --> R[CyberShield Input Router]
        R -->|Network Flow| C_NET[NetFlow Committee: CIC-IDS2017 / UNSW-NB15 / NSL-KDD]
        R -->|IoT Telemetry| C_IOT[IoT Committee: BoT-IoT / TON_IoT]
        R -->|URL / Web Request| C_WEB[Web Committee: ISCX-URL / UCI Phishing]
        R -->|Memory Dump| C_MEM[Endpoint Memory Committee: CIC-MalMem-2022]
    end

    subgraph Calibration ["2. Specialized Inference & Calibration Layer"]
        C_NET --> CAL_1[Platt / Isotonic Calibration]
        C_IOT --> CAL_2[Platt / Isotonic Calibration]
        C_WEB --> CAL_3[Platt / Isotonic Calibration]
        C_MEM --> CAL_4[Platt / Isotonic Calibration]
    end

    subgraph Aggregation ["3. Reliability Aggregation & Conflict Engine"]
        CAL_1 & CAL_2 & CAL_3 & CAL_4 --> REL[Reliability Estimator: w_i = f(F1, ECE, DataQuality, OOD)]
        CAL_1 & CAL_2 & CAL_3 & CAL_4 --> CONF[Conflict Detector: Pairwise Variance & Shannon Entropy]
        REL & CONF --> AGG[Reliability-Weighted Aggregator: P* = Σ(w_i * p_i) / Σ w_i]
    end

    subgraph Decision ["4. Decision Support, XAI & Dashboard"]
        AGG --> TS[Threat Prioritization Engine: TS in 0-100, Tier: Low/Med/High/Critical]
        TS --> XAI[Explainability Engine: TreeSHAP / KernelSHAP]
        XAI --> SCHEMA[Standardized CyberShield Model Output Schema]
        SCHEMA --> DASH[Streamlit SOC Operations Dashboard]
        SCHEMA --> LOG[Structured JSON Audit Logger]
    end
```

---

## 3. Strict Defensive Framing & Non-Goals

[DESIGN DECISION]  
CyberShield is positioned exclusively as a **Defensive ML Decision-Support and Threat-Prioritization Framework**. 

### In-Scope Functional Capabilities:
- Automated ingestion, validation, and leak-free preprocessing of structured cybersecurity telemetry.
- Routing telemetry records to appropriate domain committees without cross-modality contamination.
- Calibrating raw classifier decision scores into true probabilistic estimates.
- Computing dynamic reliability weights based on data quality, out-of-distribution distance, and historical calibration.
- Detecting inter-model disagreements to flag ambiguous threats for Tier-2 SOC human review.
- Computing transparent, interpretable Threat Scores ($0-100$) and mapping them to standardized severity tiers (Low, Medium, High, Critical).
- Providing local feature attributions via SHAP to explain exactly why an event was flagged.

### Explicit Non-Goals (Out-of-Scope):
- Autonomous network disruption, active packet injection, or automated firewall rule blocking.
- Malware execution, sandboxing, or dynamic binary payload detonation.
- Offensive penetration testing, credential stuffing, or exploit generation.
- Replacing certified cybersecurity human analysts.

---

## 4. Key Scientific and Engineering Innovations

1. **Heterogeneous Modality Preservation**: Replaces scientifically invalid "global feature pooling" with formal `DatasetAdapter` abstractions and schema-driven input routing.
2. **Probability Calibration as a First-Class Citizen**: Eliminates overconfident uncalibrated classifier scores using Platt scaling and isotonic regression evaluated via Brier Score and Expected Calibration Error (ECE).
3. **Multi-Component Reliability Weighting**: Synthesizes model reliability from empirical validation fidelity, input completeness, and feature space distance.
4. **Quantified Conflict Flagging**: Identifies when models disagree due to domain shift or boundary ambiguity, elevating the case for human triage.
5. **Reproducible & Laptop-Feasible**: Fully executable on standard student hardware (16 GB RAM, CPU-only) with deterministic seeds, data hashing, and MLflow/JSON experiment logging.
