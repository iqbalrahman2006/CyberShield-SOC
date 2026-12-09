# CyberShield: Objectives and Scope

**Document**: `docs/03_OBJECTIVES_AND_SCOPE.md`  
**Status**: [DESIGN DECISION] Finalized  

---

## 1. Project Objectives

### Primary Research & Technical Objectives:
1. **Curate and Validate 8 Authoritative Datasets**: Systematically acquire, clean, and validate 8 real-world cybersecurity datasets spanning NetFlow, IoT, Web/URLs, and Memory Forensics with zero data leakage.
2. **Build Modular Specialist Classifiers**: Train, calibrate, and tune classical tree-based ensembles (Random Forest, LightGBM, XGBoost, ExtraTrees) and linear baselines for each domain silo.
3. **Develop a Dynamic Reliability-Aware Aggregation Engine**: Implement a mathematically sound aggregation framework combining empirical model fidelity, calibration accuracy, input data completeness, and out-of-distribution Mahalanobis distance.
4. **Implement Disagreement & Conflict Detection**: Quantify inter-model variance and Shannon entropy to detect ambiguity and flag high-risk anomalies for human analyst intervention.
5. **Provide Local Explainability**: Integrate TreeSHAP and KernelSHAP to generate transparent feature attribution for every decision score.
6. **Deliver an Interactive SOC Operations Dashboard**: Build a clean, high-performance Streamlit dashboard featuring an operational Threat Scanner, Performance Benchmarks, Explainability Visualizers, and Experiment Logs.

---

## 2. Scope Boundaries

| Dimension | In-Scope (Explicitly Supported) | Out-of-Scope (Explicitly Excluded) |
| :--- | :--- | :--- |
| **Telemetry Types** | Tabular NetFlow, IoT network features, Web URL lexical attributes, Endpoint memory forensics. | Raw unstructured PCAP payload scraping, raw binary disassembly, natural language threat intelligence scraping. |
| **System Action** | Defensive decision-support, threat scoring ($0-100$), alert prioritization, SHAP explainability. | Active firewall reconfiguration, automated packet dropping, endpoint isolation, offensive counter-attacks. |
| **Execution Environment**| Offline datasets, local reproducible inference pipelines, student laptop hardware ($16\text{ GB RAM}$, CPU). | Live production enterprise sensor taps, distributed Kubernetes clusters, multi-GPU training clusters. |
| **Malware Handling** | Pre-extracted volatile memory forensic feature vectors (Volatility 3 tables). | Live execution of ransomware, trojans, or malicious binaries in active sandboxes. |
